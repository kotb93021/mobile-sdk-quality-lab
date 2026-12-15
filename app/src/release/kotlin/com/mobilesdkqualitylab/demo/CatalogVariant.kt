package com.mobilesdkqualitylab.demo

import android.app.Activity
import android.content.Intent
import android.view.ViewGroup
import android.widget.TextView

/**
 * Release has no training targets and no catalog client.
 * The missing INTERNET permission is not what removes this code.
 */
fun attachCatalog(activity: Activity, slot: ViewGroup, intent: Intent): CatalogAttachment {
    intent.removeExtra("catalog_target")
    val note = TextView(activity)
    note.text = "This build does not load a catalog."
    slot.addView(note)
    return object : CatalogAttachment {
        override fun destroy() = Unit
    }
}
