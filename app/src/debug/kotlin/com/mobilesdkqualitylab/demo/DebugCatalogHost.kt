package com.mobilesdkqualitylab.demo

import android.app.Activity
import android.content.Intent
import android.view.View
import android.view.ViewGroup
import android.widget.AdapterView
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.ProgressBar
import android.widget.Spinner
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.lifecycle.Observer
import androidx.lifecycle.ViewModelProvider

const val EXTRA_CATALOG_TARGET = "catalog_target"

fun attachCatalog(activity: Activity, slot: ViewGroup, intent: Intent): CatalogAttachment {
    val root = activity.layoutInflater.inflate(R.layout.catalog_section, slot, true)
    val owner = activity as ComponentActivity
    val viewModel = ViewModelProvider(owner)[CatalogViewModel::class.java]
    val requested = CatalogTarget.fromWireName(intent.getStringExtra(EXTRA_CATALOG_TARGET))
    if (requested != null) {
        viewModel.applyLaunchTarget(requested)
    }
    return DebugCatalogHost(root, viewModel, owner)
}

/**
 * Draws the catalog. The load lives in [CatalogViewModel].
 * Destroying this binder removes the observers. It does not cancel the load.
 */
private class DebugCatalogHost(
    root: View,
    private val viewModel: CatalogViewModel,
    activity: ComponentActivity,
) : CatalogAttachment {
    private val stateView: TextView = root.findViewById(R.id.catalog_state)
    private val countView: TextView = root.findViewById(R.id.catalog_count)
    private val messageView: TextView = root.findViewById(R.id.catalog_message)
    private val rowsView: TextView = root.findViewById(R.id.catalog_rows)
    private val operationView: TextView = root.findViewById(R.id.catalog_operation)
    private val progress: ProgressBar = root.findViewById(R.id.catalog_progress)
    private val loadButton: Button = root.findViewById(R.id.load_stories)
    private val cancelButton: Button = root.findViewById(R.id.cancel_load)
    private val uiObserver = Observer<CatalogUiState> { state -> render(state) }
    private val operationObserver = Observer<Long?> { id -> renderOperation(id) }

    init {
        val spinner = root.findViewById<Spinner>(R.id.catalog_target)
        spinner.adapter = ArrayAdapter(
            activity,
            android.R.layout.simple_spinner_item,
            CatalogTarget.entries.map { target -> target.label },
        ).also { adapter ->
            adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        }
        val initial = CatalogTarget.fromWireName(viewModel.targetWire()) ?: CatalogTarget.TRAINING
        spinner.setSelection(CatalogTarget.entries.indexOf(initial))
        spinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, position: Int, id: Long) {
                viewModel.selectTarget(CatalogTarget.entries[position])
            }

            override fun onNothingSelected(parent: AdapterView<*>?) = Unit
        }
        root.findViewById<TextView>(R.id.evaluation_timestamp).text =
            activity.getString(R.string.evaluation_timestamp)
        loadButton.setOnClickListener {
            val position = spinner.selectedItemPosition
            viewModel.startLoad(CatalogTarget.entries[position])
        }
        root.findViewById<Button>(R.id.open_playback).setOnClickListener {
            activity.startActivity(android.content.Intent(activity, PlaybackActivity::class.java))
        }
        cancelButton.setOnClickListener { viewModel.cancelLoad() }
        viewModel.uiState.observe(activity, uiObserver)
        viewModel.operationId.observe(activity, operationObserver)
    }

    override fun destroy() {
        viewModel.uiState.removeObserver(uiObserver)
        viewModel.operationId.removeObserver(operationObserver)
    }

    private fun render(state: CatalogUiState) {
        val host = stateView.context
        progress.visibility = if (state is CatalogUiState.Loading) View.VISIBLE else View.GONE
        loadButton.isEnabled = state !is CatalogUiState.Loading
        cancelButton.isEnabled = state is CatalogUiState.Loading
        rowsView.text = ""
        messageView.text = ""
        countView.text = host.getString(R.string.catalog_count_hidden)
        when (state) {
            CatalogUiState.Idle -> stateView.text = host.getString(R.string.catalog_state_idle)
            CatalogUiState.Loading -> stateView.text = host.getString(R.string.catalog_state_loading)
            is CatalogUiState.Content -> {
                stateView.text = host.getString(R.string.catalog_state_content)
                countView.text = host.getString(R.string.catalog_count_value, state.stories.size)
                rowsView.text = state.stories.joinToString(separator = "\n", transform = ::formatStoryLine)
            }
            CatalogUiState.Empty -> {
                stateView.text = host.getString(R.string.catalog_state_empty)
                countView.text = host.getString(R.string.catalog_count_value, 0)
                messageView.text = CATALOG_EMPTY_MESSAGE
            }
            is CatalogUiState.Error -> {
                stateView.text = host.getString(R.string.catalog_state_error)
                messageView.text = state.message
            }
        }
    }

    private fun renderOperation(id: Long?) {
        operationView.text = if (id == null) {
            operationView.context.getString(R.string.catalog_operation_none)
        } else {
            operationView.context.getString(R.string.catalog_operation_value, id)
        }
    }
}
