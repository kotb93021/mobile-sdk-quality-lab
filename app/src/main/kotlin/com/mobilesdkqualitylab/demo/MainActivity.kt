package com.mobilesdkqualitylab.demo

import android.content.pm.PackageInfo
import androidx.activity.ComponentActivity
import android.os.Build
import android.os.Bundle
import android.util.Log
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.widget.Button
import android.widget.TextView
import com.mobilesdkqualitylab.sdk.isExpired

/**
 * Diagnostic host for REQ-006.
 *
 * Smoke cases call [isExpired]. Expected Booleans are case data.
 * Catalog controls come from the build variant. This activity draws the
 * latest state. It does not own the catalog load.
 */
class MainActivity : ComponentActivity() {
    private var catalog: CatalogAttachment? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        applySystemBarPadding(findViewById(R.id.content_scroll))
        Log.i(TAG, "activity created id=${System.identityHashCode(this)}")
        findViewById<TextView>(R.id.runtime_api_level).text =
            getString(R.string.runtime_api_level, Build.VERSION.SDK_INT)
        findViewById<TextView>(R.id.build_variant).text =
            getString(R.string.build_variant, BuildConfig.BUILD_TYPE)
        findViewById<TextView>(R.id.application_info).text = applicationInformation()
        findViewById<TextView>(R.id.smoke_status).text = getString(R.string.smoke_not_run)
        findViewById<Button>(R.id.run_smoke_check).setOnClickListener { runSmokeCheck() }
        catalog = attachCatalog(this, findViewById(R.id.catalog_slot), intent)
    }

    override fun onDestroy() {
        catalog?.destroy()
        catalog = null
        super.onDestroy()
    }

    private fun applicationInformation(): String {
        val info: PackageInfo = packageManager.getPackageInfo(packageName, 0)
        val versionCode = if (Build.VERSION.SDK_INT >= 28) {
            info.longVersionCode
        } else {
            @Suppress("DEPRECATION")
            info.versionCode.toLong()
        }
        return getString(
            R.string.application_information,
            packageName,
            info.versionName ?: "unknown",
            versionCode,
        )
    }

    private fun runSmokeCheck() {
        Log.i(TAG, "smoke execution started")
        val results = StringBuilder()
        var failures = 0
        for (case in SMOKE_CASES) {
            val line = evaluate(case)
            if (!line.startsWith("PASS")) {
                failures += 1
            }
            results.append(line).append('\n')
            Log.i(TAG, line)
        }
        val aggregate = if (failures == 0) "PASS" else "FAIL"
        results.append(getString(R.string.smoke_aggregate, aggregate))
        val shown = results.toString().trimEnd()
        Log.i(TAG, "aggregate smoke outcome $aggregate")
        findViewById<TextView>(R.id.smoke_status).text = shown
    }

    private fun evaluate(case: SmokeCase): String {
        return try {
            val actual = isExpired(case.currentTime, case.expiryTime)
            val mark = if (actual == case.expected) "PASS" else "FAIL"
            "$mark ${case.id} expected=${case.expected} actual=$actual currentTime=${case.currentTime} expiryTime=${case.expiryTime}"
        } catch (thrown: Exception) {
            "FAIL ${case.id} expected=${case.expected} actual=EXCEPTION ${thrown.javaClass.simpleName}"
        }
    }

    private fun applySystemBarPadding(view: View) {
        val extra = (24 * resources.displayMetrics.density).toInt()
        view.setOnApplyWindowInsetsListener { target, insets ->
            val top: Int
            val bottom: Int
            val left: Int
            val right: Int
            if (Build.VERSION.SDK_INT >= 30) {
                val bars = insets.getInsets(WindowInsets.Type.systemBars())
                top = bars.top
                bottom = bars.bottom
                left = bars.left
                right = bars.right
            } else {
                @Suppress("DEPRECATION")
                top = insets.systemWindowInsetTop
                @Suppress("DEPRECATION")
                bottom = insets.systemWindowInsetBottom
                @Suppress("DEPRECATION")
                left = insets.systemWindowInsetLeft
                @Suppress("DEPRECATION")
                right = insets.systemWindowInsetRight
            }
            target.setPadding(left + extra, top + extra, right + extra, bottom + extra)
            insets
        }
        view.requestApplyInsets()
    }

    private data class SmokeCase(
        val id: String,
        val currentTime: Long,
        val expiryTime: Long,
        val expected: Boolean,
    )

    companion object {
        const val TAG = "SDKQualityLab"

        private val SMOKE_CASES = listOf(
            SmokeCase("AND-001", 999L, 1000L, false),
            SmokeCase("AND-002", 1000L, 1000L, true),
            SmokeCase("AND-003", 1001L, 1000L, true),
        )
    }
}
