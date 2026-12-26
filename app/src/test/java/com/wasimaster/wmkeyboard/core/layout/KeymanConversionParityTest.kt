package com.wasimaster.wmkeyboard.core.layout

import java.io.File
import java.security.MessageDigest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * The committed Keyman layouts are the pack the release pins.
 *
 * 862 of the shipped grids are generated, and generated files rot in two
 * directions. Someone edits one by hand and the next pipeline run silently
 * reverts it; or the converter changes and nobody reruns the pipeline, so the
 * committed assets quietly stop being what the code would make. Neither shows up
 * anywhere else: every other test reads the committed file and finds it valid,
 * because it is.
 *
 * This fork does not run the pipeline: it ships the grids from the data
 * repository's current pack (the December 2025 one, `58ba390f...`), because the
 * standard build downloads the Keyman layouts on demand from that repository,
 * pinned by digest, and this fork does not publish a pack of its own. So the
 * invariant here is not "matches a fresh conversion" but "hashes, by the same
 * scheme the app checks on install (KeymanLayoutPack.digestOf), to the digest
 * that pack's asset is named by" — any hand-edit, any partial pipeline rerun,
 * any merge that touches one grid breaks it, the same way it would break the
 * phone's download. The release's publish job checks the same thing against the
 * live repository; this test fails earlier, in CI, before anything is built.
 */
class KeymanConversionParityTest {

    private val fixtures = File("../core/keyman/src/test/resources/touch")

    @Test
    fun `the vendored sources are still there`() {
        assertTrue(
            "touch-layout fixtures missing at ${fixtures.absolutePath}",
            fixtures.isDirectory,
        )
    }

    @Test
    fun `every committed layout hashes to the pack the release pins`() {
        // The digest scheme KeymanLayoutPack.digestOf checks a downloaded pack
        // with, entry by entry in name order: name, NUL, size in decimal, NUL,
        // bytes. Reimplemented over the committed files (not a zip) so the test
        // needs no Android machinery.
        val dir = File("src/main/assets/layouts")
        val files = dir.listFiles { f -> f.name.startsWith("kmn_") && f.name.endsWith(".wmlayout.json") }
            .orEmpty()
            .sortedBy { it.name }
        assertTrue("no committed Keyman layouts at ${dir.absolutePath}", files.isNotEmpty())

        val digest = MessageDigest.getInstance("SHA-256")
        var raw = 0L
        for (file in files) {
            val bytes = file.readBytes()
            raw += bytes.size
            digest.update(file.name.encodeToByteArray())
            digest.update(0)
            digest.update(bytes.size.toString().encodeToByteArray())
            digest.update(0)
            digest.update(bytes)
        }
        val hash = digest.digest().joinToString("") { "%02x".format(it) }

        // The December 2025 pack in wasi-master/wmkeyboard-data's `layouts`
        // release, which the standard build pins and fetches. A fork that
        // publishes its own pack changes this constant (and the pin follows it
        // out of the build, so the release's publish check stays the arbiter).
        val pinned = "58ba390f3ac0eb1b6f44e4ebdd9f97c1d9a5e866a6187215abf4711811292d36"
        assertEquals(
            "the committed grids no longer hash to the pinned pack ($pinned); " +
                "they hash to $hash. Either a grid was hand-edited, or the pack " +
                "was exchanged without updating this constant. See the class doc.",
            pinned,
            hash,
        )
        println("keyman parity: ${files.size} grids hash to the pinned pack $hash ($raw bytes)")
    }

    /**
     * Every committed Keyman layout names the keyboard its rules come from.
     * Without a binding the engine has nothing to look up, so the layout would
     * type its key caps for ever with no way for the user to fix it.
     */
    @Test
    fun `every committed keyman layout carries a rule binding`() {
        val assets = File("src/main/assets/layouts")
            .listFiles { f -> f.name.startsWith("kmn_") }
            .orEmpty()
        assertTrue("no Keyman layouts are committed", assets.isNotEmpty())

        val missing = assets.mapNotNull { file ->
            val layout = LayoutFile.decode(file.readText())?.layout
            when {
                layout == null -> "${file.name} (did not decode)"
                layout.keyman == null -> "${file.name} (no binding)"
                layout.keyman?.keyboardId.isNullOrBlank() -> "${file.name} (blank keyboard id)"
                else -> null
            }
        }
        assertEquals("committed Keyman layouts without a usable binding", emptyList<String>(), missing)
    }

    /**
     * The binding must name the keyboard the file is named after. A mismatch
     * downloads one keyboard's rules and runs them against another's grid, which
     * types plausible-looking nonsense rather than failing.
     */
    @Test
    fun `each binding names the keyboard the file is named after`() {
        val wrong = File("src/main/assets/layouts")
            .listFiles { f -> f.name.startsWith("kmn_") }
            .orEmpty()
            .mapNotNull { file ->
                val id = file.name.removePrefix("kmn_").removeSuffix(".wmlayout.json")
                val binding = LayoutFile.decode(file.readText())?.layout?.keyman ?: return@mapNotNull null
                if (binding.keyboardId == id) null else "${file.name} -> ${binding.keyboardId}"
            }
        assertEquals("bindings pointing at another keyboard", emptyList<String>(), wrong)
    }
}
