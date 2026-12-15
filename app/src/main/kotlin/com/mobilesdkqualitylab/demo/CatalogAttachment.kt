package com.mobilesdkqualitylab.demo

/**
 * Catalog controls are supplied by the build variant.
 *
 * Release does not include training URLs, tokens, or the target selector.
 * Removing INTERNET from the release manifest is a separate restriction.
 */
interface CatalogAttachment {
    fun destroy()
}
