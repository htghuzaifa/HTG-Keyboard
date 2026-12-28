package com.wasimaster.wmkeyboard.ime

import android.content.ComponentName
import android.content.Context
import android.os.Build
import android.view.inputmethod.InputMethodManager
import com.wasimaster.wmkeyboard.core.dictionaries.DictionaryCatalog
import com.wasimaster.wmkeyboard.core.dictionaries.DictionaryStore
import com.wasimaster.wmkeyboard.core.directboot.DirectBoot
import com.wasimaster.wmkeyboard.core.debug.DebugLog
import com.wasimaster.wmkeyboard.core.layout.BuiltInLayouts
import com.wasimaster.wmkeyboard.core.layout.language
import com.wasimaster.wmkeyboard.core.layout.resolveLayout
import com.wasimaster.wmkeyboard.core.settings.KeyboardSettings
import com.wasimaster.wmkeyboard.core.settings.SettingsRepository
import com.wasimaster.wmkeyboard.core.settings.switchLayoutIds
import com.wasimaster.wmkeyboard.core.util.AppName
import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

/**
 * Keeps the subtypes the OS lists for this keyboard fresh from the process
 * start, in the settings app as much as in the keyboard.
 *
 * [WMKeyboardService.registerSubtypes] has always done this, but only once the
 * keyboard itself runs. A subtype's name is a resource id, and an update can
 * shift those ids, so until the keyboard runs again the system keeps listing
 * the subtypes it remembered from before — whose name ids now resolve to
 * unrelated strings. That is how the keyboard picker grew an entry reading
 * "Archive" under one version and "Use data" under the next. Every process
 * start re-registers them with the ids of the build actually installed — and
 * an update restarts the process to deliver MY_PACKAGE_REPLACED, so this runs
 * before any picker can be opened, not only once someone types.
 *
 * The keyboard keeps its own registration beside this one: its call also
 * nudges the OS switcher onto the active language, which only the keyboard
 * knows. Both build the same subtypes.
 */
object OsSubtypes {

    private val scope = CoroutineScope(
        SupervisorJob() + Dispatchers.Default +
            CoroutineExceptionHandler { _, failure -> DebugLog.e("OsSubtypes", "watch failed", failure) },
    )

    @Volatile
    private var started = false

    /** The signature of what was last registered here; see [register]. */
    @Volatile
    private var registeredSig: String? = null

    /** Follows the settings from the process start, as the app's other watchers do. */
    fun start(context: Context, repository: SettingsRepository) {
        if (started) return
        started = true
        val app = context.applicationContext
        scope.launch {
            // A failure in one pass must not end the watch: the next settings
            // emission, and the one after the unlock, still get their turn.
            repository.settings.collect {
                runCatching { register(app, it) }
                    .onFailure { DebugLog.e("OsSubtypes", "register failed", it) }
            }
        }
    }

    /**
     * What [WMKeyboardService.registerSubtypes] writes, read here from any
     * process of the app. The signature diff is this object's own, and the
     * keyboard's is its own: after a change both may write the same list, once
     * each, which the framework takes as the no-op it is.
     *
     * Before the first unlock the store reads as the defaults, so this
     * registers the default layout's subtype — which still replaces whatever
     * a previous version left; the unlock re-emits the real settings and this
     * registers again.
     */
    fun register(context: Context, settings: KeyboardSettings) {
        val listed = settings.switchLayoutIds().toSet()
        val ids = settings.enabledLayoutIds.ifEmpty { listOf(BuiltInLayouts.DEFAULT_ID) }
            .filter { it in listed || it == settings.activeLayoutId }
            .ifEmpty { listOf(BuiltInLayouts.DEFAULT_ID) }
        val labelRes = imeLabelRes(context)
        val nameResId = subtypeNameResId(context, settings)
        val regions = dictionaryRegions(context)
        val languageOnly = if (settings.osLanguageSwitcher || labelRes == 0) {
            null
        } else {
            val spec = resolveLayout(settings.customLayouts, settings.activeLayoutId)
            languageOnlySubtype(spec, labelRes, regions[spec.language().id])
        }
        val sig = if (!settings.osLanguageSwitcher) "off#${languageOnly?.languageTag.orEmpty()}"
        else "${ids.joinToString(",")}#$nameResId#$regions"
        if (sig == registeredSig) return
        val subtypes = if (settings.osLanguageSwitcher) {
            ids.map { id ->
                val spec = resolveLayout(settings.customLayouts, id)
                subtypeFor(spec, nameResId, regions[spec.language().id])
            }.toTypedArray()
        } else {
            listOfNotNull(languageOnly).toTypedArray()
        }
        val imm = context.getSystemService(InputMethodManager::class.java) ?: return
        val imeId = ComponentName(context, WMKeyboardService::class.java).flattenToShortString()
        runCatching { imm.setAdditionalInputMethodSubtypes(imeId, subtypes) }
            .onSuccess {
                registeredSig = sig
                // Same call the keyboard makes, so the switcher's ticked set
                // follows a registration from here too. The subtype ids are
                // stable, so this writes the same hashes it already holds.
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
                    runCatching {
                        imm.setExplicitlyEnabledInputMethodSubtypes(imeId, subtypes.map { it.hashCode() }.toIntArray())
                    }
                }
            }
    }

    /** [WMKeyboardService.registerSubtypes]'s name pick: the app name first, or not. */
    private fun subtypeNameResId(context: Context, settings: KeyboardSettings): Int = when {
        !settings.subtypeAppNameFirst -> 0
        AppName.isShort(context) -> R.string.subtype_app_label_short
        else -> R.string.subtype_app_label
    }

    /** The IME's manifest label, as a resource id; 0 when it cannot be read. */
    private fun imeLabelRes(context: Context): Int = runCatching {
        @Suppress("DEPRECATION")
        context.packageManager.getServiceInfo(
            ComponentName(context, WMKeyboardService::class.java),
            0,
        ).labelRes
    }.getOrDefault(0)

    /**
     * The regions of the downloaded word lists, where a language has more than
     * one. Nothing before the first unlock: there is no credential-encrypted
     * storage then, not even the files directory itself, and the keyboard reads
     * none of this then either. The unlock re-emits the settings and this
     * registers again with the regions in.
     */
    private fun dictionaryRegions(context: Context): Map<String, String> {
        if (!DirectBoot.isUserUnlocked(context)) return emptyMap()
        return runCatching {
            buildMap {
                for (langId in DictionaryCatalog.regionalLanguageIds) {
                    val entryId = DictionaryStore.sourceEntryId(context.filesDir, langId) ?: continue
                    DictionaryCatalog.byId(entryId)?.region?.let { put(langId, it) }
                }
            }
        }.getOrDefault(emptyMap())
    }
}
