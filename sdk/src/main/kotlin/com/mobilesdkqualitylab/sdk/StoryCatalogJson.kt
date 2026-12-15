package com.mobilesdkqualitylab.sdk

import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/**
 * REQ-005. Converts a story catalog payload into [Story] values.
 *
 * The parser reads the JSON tree directly. It does not use generated serializers.
 * It does not apply [availableStories]. Expired stories stay in the returned list.
 * Unknown fields are ignored. A missing field is not the same as JSON null.
 */
internal fun parseStoryCatalog(payload: String): List<Story> {
    val rootElement = try {
        Json.parseToJsonElement(payload)
    } catch (exception: SerializationException) {
        throw StorySourceException(
            "The response body is not valid JSON.",
            exception,
        )
    }

    val root = rootElement as? JsonObject
        ?: throw StorySourceException("The response root must be a JSON object.")
    val storiesElement = root["stories"]
        ?: throw StorySourceException("The stories field is required.")
    val stories = storiesElement as? JsonArray
        ?: throw StorySourceException("The stories field must be a JSON array.")

    return stories.map(::parseStory)
}

private fun parseStory(element: kotlinx.serialization.json.JsonElement): Story {
    val story = element as? JsonObject
        ?: throw StorySourceException("Each story must be a JSON object.")
    val idElement = story["id"]
        ?: throw StorySourceException("Each story id is required.")
    val idPrimitive = idElement as? JsonPrimitive
    if (idPrimitive == null || !idPrimitive.isString) {
        throw StorySourceException("Each story id must be a JSON string.")
    }

    val expiresElement = story["expiresAtMillis"]
        ?: throw StorySourceException("Each story expiresAtMillis is required.")

    return Story(
        id = idPrimitive.content,
        expiresAtMillis = parseExpiration(expiresElement),
    )
}

private fun parseExpiration(element: kotlinx.serialization.json.JsonElement): Long? {
    if (element == JsonNull) {
        return null
    }
    val primitive = element as? JsonPrimitive
        ?: throw StorySourceException("expiresAtMillis must be a JSON integer or null.")
    if (primitive.isString) {
        throw StorySourceException(
            "expiresAtMillis must be a JSON integer or null, not a string.",
        )
    }

    val literal = primitive.content
    if (!isJsonIntegerLiteral(literal)) {
        throw StorySourceException("expiresAtMillis must be a JSON integer.")
    }
    return try {
        literal.toLong()
    } catch (exception: NumberFormatException) {
        throw StorySourceException(
            "expiresAtMillis is not a Long.",
            exception,
        )
    }
}

private fun isJsonIntegerLiteral(literal: String): Boolean {
    var index = 0
    if (literal.startsWith('-')) {
        index = 1
    }
    if (index >= literal.length) {
        return false
    }
    if (literal[index] == '0') {
        return index == literal.lastIndex
    }
    while (index < literal.length) {
        if (literal[index] !in '0'..'9') {
            return false
        }
        index += 1
    }
    return true
}
