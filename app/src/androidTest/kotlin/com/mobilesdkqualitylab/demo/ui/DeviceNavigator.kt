package com.mobilesdkqualitylab.demo.ui

import android.content.Intent
import android.os.SystemClock
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.uiautomator.By
import androidx.test.uiautomator.Direction
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.UiObject2
import androidx.test.uiautomator.Until

/**
 * Device-level helpers for UI Automator journeys.
 *
 * Clicks go through [UiObject2.click], which injects user-level input.
 * That is not [android.view.View.performClick] on the main thread.
 */
internal class DeviceNavigator(
    private val device: UiDevice = UiDevice.getInstance(
        InstrumentationRegistry.getInstrumentation(),
    ),
) {
    fun device(): UiDevice = device

    fun launchCatalog(catalogTarget: String? = null) {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        context.packageManager.getLaunchIntentForPackage(PACKAGE)?.let { intent ->
            intent.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TASK or Intent.FLAG_ACTIVITY_NEW_TASK)
            if (catalogTarget != null) {
                intent.putExtra(EXTRA_CATALOG_TARGET, catalogTarget)
            }
            context.startActivity(intent)
        } ?: run {
            val command = buildString {
                append("am start -n $PACKAGE/.MainActivity")
                append(" -a android.intent.action.MAIN")
                append(" -c android.intent.category.LAUNCHER")
                if (catalogTarget != null) {
                    append(" --es $EXTRA_CATALOG_TARGET $catalogTarget")
                }
            }
            device.executeShellCommand(command)
        }
        waitForPackage(PACKAGE, 20_000)
        waitForResource("run_smoke_check", 30_000)
    }

    fun bringCatalogToFront(catalogTarget: String? = null) {
        val command = buildString {
            append("am start -n $PACKAGE/.MainActivity")
            if (catalogTarget != null) {
                append(" --es $EXTRA_CATALOG_TARGET $catalogTarget")
            }
        }
        device.executeShellCommand(command)
        waitForPackage(PACKAGE, 15_000)
    }

    /**
     * Brings the existing task forward without clearing it.
     * Used after Home so a still-alive PlaybackActivity can stay on top.
     */
    fun resumeApp() {
        device.executeShellCommand(
            "monkey -p $PACKAGE -c android.intent.category.LAUNCHER 1",
        )
        waitForPackage(PACKAGE, 15_000)
    }

    fun pressHome() {
        // Same class of issue as pressBack: UiDevice.pressHome() can return false
        // after the key was already delivered on this emulator image. Deliver HOME
        // once via shell (KEYCODE_HOME = 3) and assert the launcher leaves our package.
        device.executeShellCommand("input keyevent 3")
        SystemClock.sleep(500)
        val leftApp = !device.currentPackageName.equals(PACKAGE, ignoreCase = true)
        assertTrue("HOME was not delivered", leftApp)
    }

    /**
     * Delivers exactly one Back navigation.
     *
     * ADB evidence on this emulator: one `input keyevent 4` leaves
     * PlaybackActivity, returns to MainActivity, releases the player, and
     * keeps Catalog state: Content. [UiDevice.pressBack] returned false after
     * already delivering Back; pairing that with a shell keyevent finished
     * MainActivity and closed the catalog owner. Use one shell Back only.
     */
    fun pressBack() {
        device.executeShellCommand("input keyevent 4")
        SystemClock.sleep(500)
    }

    fun hasResource(resourceName: String): Boolean {
        return try {
            device.findObject(By.res(PACKAGE, resourceName)) != null
        } catch (_: Throwable) {
            false
        }
    }

    fun currentPackage(): String = device.currentPackageName ?: ""

    fun waitForPackage(packageName: String, timeoutMs: Long) {
        assertTrue(
            "package $packageName did not appear",
            device.wait(Until.hasObject(By.pkg(packageName).depth(0)), timeoutMs),
        )
    }

    fun waitForResource(resourceName: String, timeoutMs: Long): UiObject2 {
        val selector = By.res(PACKAGE, resourceName)
        val deadline = SystemClock.uptimeMillis() + timeoutMs
        var last = "none"
        while (SystemClock.uptimeMillis() < deadline) {
            try {
                val found = device.wait(Until.findObject(selector), 2_000)
                if (found != null) {
                    return found
                }
                last = "missing $resourceName"
            } catch (thrown: Throwable) {
                last = thrown.javaClass.simpleName + " " + (thrown.message ?: "")
            }
            SystemClock.sleep(250)
        }
        throw AssertionError("resource not ready; last=$last")
    }

    fun clickResource(resourceName: String, timeoutMs: Long = 15_000) {
        val deadline = SystemClock.uptimeMillis() + timeoutMs
        var last = "none"
        while (SystemClock.uptimeMillis() < deadline) {
            try {
                val node = device.findObject(By.res(PACKAGE, resourceName))
                if (node != null) {
                    val bounds = node.visibleBounds
                    if (bounds.width() <= 0 || bounds.height() <= 0) {
                        last = "offscreen $resourceName"
                        device.findObject(By.scrollable(true))?.swipe(Direction.UP, 0.4f)
                            ?: device.swipe(
                                device.displayWidth / 2,
                                (device.displayHeight * 0.75).toInt(),
                                device.displayWidth / 2,
                                (device.displayHeight * 0.35).toInt(),
                                12,
                            )
                        SystemClock.sleep(200)
                        continue
                    }
                    node.click()
                    return
                }
                last = "missing $resourceName"
            } catch (thrown: Throwable) {
                last = thrown.javaClass.simpleName + " " + (thrown.message ?: "")
            }
            SystemClock.sleep(250)
        }
        dumpFailure("click $resourceName", last)
        throw AssertionError("click failed; last=$last")
    }

    fun waitForResourceText(resourceName: String, expected: String, timeoutMs: Long) {
        val selector = By.res(PACKAGE, resourceName).text(expected)
        val found = device.wait(Until.findObject(selector), timeoutMs)
        if (found == null) {
            val actual = try {
                textOf(resourceName, 1_000)
            } catch (thrown: Throwable) {
                thrown.message ?: "unreadable"
            }
            dumpFailure("wait text $resourceName", "expected=$expected actual=$actual")
            throw AssertionError("text not observed; expected=$expected actual=$actual")
        }
    }

    fun textOf(resourceName: String, timeoutMs: Long = 3_000): String {
        val deadline = SystemClock.uptimeMillis() + timeoutMs
        var last = "none"
        while (SystemClock.uptimeMillis() < deadline) {
            try {
                val node = device.findObject(By.res(PACKAGE, resourceName))
                if (node != null) {
                    return node.text ?: ""
                }
                last = "missing $resourceName"
            } catch (thrown: Throwable) {
                last = thrown.javaClass.simpleName + " " + (thrown.message ?: "")
            }
            SystemClock.sleep(150)
        }
        throw AssertionError("text not readable; last=$last")
    }

    fun waitUntil(timeoutMs: Long, label: String, probe: () -> Boolean) {
        val deadline = SystemClock.uptimeMillis() + timeoutMs
        var last = "none"
        while (SystemClock.uptimeMillis() < deadline) {
            try {
                if (probe()) {
                    return
                }
                last = "condition false"
            } catch (thrown: Throwable) {
                last = thrown.javaClass.simpleName + " " + (thrown.message ?: "")
            }
            SystemClock.sleep(250)
        }
        dumpFailure(label, last)
        throw AssertionError("$label; last=$last")
    }

    fun scrollToTop() {
        repeat(4) {
            val scroller = device.findObject(By.scrollable(true)) ?: return
            scroller.swipe(Direction.DOWN, 0.8f)
            SystemClock.sleep(200)
        }
    }

    fun dumpFailure(label: String, detail: String) {
        val hierarchy = try {
            device.executeShellCommand("uiautomator dump /sdcard/mob-fail.xml")
            device.executeShellCommand("cat /sdcard/mob-fail.xml").take(4_000)
        } catch (thrown: Throwable) {
            thrown.javaClass.simpleName + " " + (thrown.message ?: "")
        }
        println("MOB_DIAG $label detail=$detail hierarchy=$hierarchy")
    }

    private fun assertTrue(message: String, value: Boolean) {
        if (!value) {
            throw AssertionError(message)
        }
    }

    companion object {
        const val PACKAGE = "com.mobilesdkqualitylab.demo"
        const val EXTRA_CATALOG_TARGET = "catalog_target"
    }
}
