package com.mobilesdkqualitylab.demo

/**
 * Debug-only stand-in for one catalog load.
 *
 * Instrumented tests set [source] and clear it afterwards. A null source
 * leaves the HTTP path unchanged. The release variant does not contain this type.
 */
internal fun interface CatalogLoadSource {
    fun load(target: CatalogTarget, call: OwnedCall): CatalogUiState
}

internal object CatalogLoadOverride {
    @Volatile
    var source: CatalogLoadSource? = null
}
