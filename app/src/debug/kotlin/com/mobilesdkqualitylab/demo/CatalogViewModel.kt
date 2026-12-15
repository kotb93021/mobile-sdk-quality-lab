package com.mobilesdkqualitylab.demo

import android.os.Handler
import android.os.Looper
import android.util.Log
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import com.mobilesdkqualitylab.sdk.HttpStorySource
import com.mobilesdkqualitylab.sdk.StoriesSDK
import com.mobilesdkqualitylab.sdk.StoryLoadResult
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

/**
 * Owns one catalog load for the activity that created it.
 *
 * A configuration change keeps this object. Process death creates a new one.
 * This object does not keep an activity, a view, or a view callback.
 * The catalog body is not written into [SavedStateHandle].
 */
class CatalogViewModel(
    private val savedState: SavedStateHandle,
) : ViewModel() {
    private val mainThread = Handler(Looper.getMainLooper())
    private val executor: ExecutorService = Executors.newSingleThreadExecutor()
    private val ui = MutableLiveData<CatalogUiState>(CatalogUiState.Idle)
    private val operation = MutableLiveData<Long?>(null)
    private var ownedCall: OwnedCall? = null
    private val coordinator = CatalogLoadCoordinator { state ->
        ui.value = state
    }

    val uiState: LiveData<CatalogUiState> = ui
    val operationId: LiveData<Long?> = operation

    val ownerId: Int = System.identityHashCode(this)

    init {
        val wire = savedState.get<String>(KEY_TARGET) ?: CatalogTarget.TRAINING.wireName
        val target = CatalogTarget.fromWireName(wire) ?: CatalogTarget.TRAINING
        coordinator.noteTarget(target.wireName)
        val requested = savedState.get<Boolean>(KEY_REQUESTED) == true
        Log.i(TAG, "catalog owner created id=$ownerId requested=$requested target=${target.wireName}")
        if (requested) {
            startLoad(target)
        }
    }

    fun targetWire(): String {
        return savedState.get<String>(KEY_TARGET) ?: CatalogTarget.TRAINING.wireName
    }

    fun applyLaunchTarget(target: CatalogTarget) {
        if (savedState.contains(KEY_TARGET)) {
            return
        }
        selectTarget(target)
    }

    fun startLoad(target: CatalogTarget) {
        onMain {
            val generation = coordinator.load(target.wireName)
            if (generation == null) {
                Log.i(TAG, "catalog load skipped because a load is already active")
                return@onMain
            }
            savedState[KEY_TARGET] = target.wireName
            savedState[KEY_REQUESTED] = true
            replaceCall(generation, target)
        }
    }

    fun cancelLoad() {
        onMain {
            coordinator.cancel()
            retireCall("cancel")
            savedState[KEY_REQUESTED] = false
            operation.value = null
            Log.i(TAG, "catalog load cancelled owner=$ownerId")
        }
    }

    fun selectTarget(target: CatalogTarget) {
        onMain {
            savedState[KEY_TARGET] = target.wireName
            if (!coordinator.changeTarget(target.wireName)) {
                return@onMain
            }
            retireCall("target")
            savedState[KEY_REQUESTED] = false
            operation.value = null
            Log.i(TAG, "catalog target changed owner=$ownerId target=${target.wireName}")
        }
    }

    override fun onCleared() {
        coordinator.close()
        retireCall("closed")
        executor.shutdownNow()
        Log.i(TAG, "catalog owner closed id=$ownerId")
        super.onCleared()
    }

    private fun retireCall(reason: String) {
        val current = ownedCall ?: return
        ownedCall = null
        val outcome = current.cancel()
        Log.i(
            TAG,
            "catalog call cancel reason=$reason owner=$ownerId " +
                "bound=${outcome.bound} callCanceled=${outcome.callCanceled}",
        )
    }

    private fun replaceCall(generation: Long, target: CatalogTarget) {
        retireCall("replaced")
        val call = OwnedCall()
        ownedCall = call
        operation.value = generation
        Log.i(TAG, "catalog load started generation=$generation target=${target.wireName} owner=$ownerId")
        executor.execute {
            val state = readCatalog(target, call)
            onMain {
                val accepted = coordinator.publishResult(generation, state)
                if (!accepted) {
                    Log.i(TAG, "catalog result dropped generation=$generation owner=$ownerId")
                } else {
                    Log.i(TAG, "catalog load finished generation=$generation state=${stateName(state)} owner=$ownerId")
                }
            }
        }
    }

    private fun readCatalog(target: CatalogTarget, call: OwnedCall): CatalogUiState {
        val override = CatalogLoadOverride.source
        if (override != null) {
            return override.load(target, call)
        }
        return try {
            val sdk = StoriesSDK(
                HttpStorySource(
                    target.endpoint,
                    trainingCatalogClient(target.endpoint, target.token, call),
                ),
            )
            val result = sdk.loadAvailableStories(EVALUATION_TIME_MILLIS)
            if (result is StoryLoadResult.Failure) {
                Log.i(TAG, "catalog result Failure without a public error detail")
            }
            mapLoadResult(result)
        } catch (thrown: Exception) {
            Log.i(TAG, "catalog load exception ${thrown.javaClass.simpleName}")
            stateAfterUnexpectedFailure()
        }
    }

    private fun onMain(block: () -> Unit) {
        if (Looper.myLooper() == Looper.getMainLooper()) {
            block()
        } else {
            mainThread.post(block)
        }
    }

    private fun stateName(state: CatalogUiState): String {
        return when (state) {
            CatalogUiState.Idle -> "Idle"
            CatalogUiState.Loading -> "Loading"
            is CatalogUiState.Content -> "Content"
            CatalogUiState.Empty -> "Empty"
            is CatalogUiState.Error -> "Error"
        }
    }

    companion object {
        const val KEY_TARGET = "catalog_target"
        const val KEY_REQUESTED = "catalog_requested"
        private const val TAG = "SDKQualityLab"
    }
}
