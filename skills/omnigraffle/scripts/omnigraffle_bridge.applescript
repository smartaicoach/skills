#!/usr/bin/osascript
--
-- omnigraffle_bridge.applescript - native OmniGraffle automation bridge.
--
-- Usage: osascript omnigraffle_bridge.applescript <operation> [args...]
--
-- Operations:
--   application-info
--   open <path>
--   create
--   save-copy <path> <output>
--   close <path>
--   reopen <path>
--   import-svg <svg-path> <output>
--   export-pdf <path> <output>
--   export-png <path> <output>
--   export-svg <path> <output>
--   inventory-native <path>
--   validate-open <path>
--   combine-svgs <output> <svg1> [svg2 ...]
--
-- This script locates OmniGraffle by bundle identifier rather than a hardcoded
-- application name, and every operation that depends on a specific scripting
-- capability is guarded so a missing capability is reported, not silently
-- worked around. See references/automation.md for the reasoning.

on run argv
	if (count of argv) is 0 then
		return "{\"error\": \"no operation given. Usage: osascript omnigraffle_bridge.applescript <operation> [args...]\"}"
	end if

	set theOperation to item 1 of argv
	set restArgs to {}
	if (count of argv) > 1 then
		set restArgs to items 2 thru (count of argv) of argv
	end if

	try
		if theOperation is "application-info" then
			return my applicationInfo()
		else if theOperation is "open" then
			return my openDocument(item 1 of restArgs)
		else if theOperation is "create" then
			return my createDocument()
		else if theOperation is "save-copy" then
			return my saveCopy(item 1 of restArgs, item 2 of restArgs)
		else if theOperation is "close" then
			return my closeDocument(item 1 of restArgs)
		else if theOperation is "reopen" then
			return my reopenDocument(item 1 of restArgs)
		else if theOperation is "import-svg" then
			return my importSVG(item 1 of restArgs, item 2 of restArgs)
		else if theOperation is "export-pdf" then
			return my exportDocument(item 1 of restArgs, item 2 of restArgs, "pdf")
		else if theOperation is "export-png" then
			return my exportDocument(item 1 of restArgs, item 2 of restArgs, "png")
		else if theOperation is "export-svg" then
			return my exportDocument(item 1 of restArgs, item 2 of restArgs, "svg")
		else if theOperation is "inventory-native" then
			return my inventoryNative(item 1 of restArgs)
		else if theOperation is "validate-open" then
			return my validateOpen(item 1 of restArgs)
		else if theOperation is "combine-svgs" then
			set outputPath to item 1 of restArgs
			set svgList to {}
			if (count of restArgs) > 1 then
				set svgList to items 2 thru (count of restArgs) of restArgs
			end if
			return my combineSVGs(svgList, outputPath)
		else
			return "{\"error\": \"unknown operation: " & theOperation & "\"}"
		end if
	on error errMsg number errNum
		return "{\"error\": \"" & my jsonEscape(errMsg) & "\", \"error_number\": " & errNum & ", \"operation\": \"" & theOperation & "\"}"
	end try
end run

-- --------------------------------------------------------------------------
-- Locate OmniGraffle by bundle identifier, never by a hardcoded app name.
-- --------------------------------------------------------------------------

on resolveAppPath()
	set foundPath to ""
	try
		set foundPath to do shell script "mdfind \"kMDItemCFBundleIdentifier == 'com.omnigroup.OmniGraffle*'\" | head -1"
	end try
	if foundPath is "" then
		-- Spotlight may be off; fall back to the conventional install locations.
		try
			set foundPath to do shell script "ls -d /Applications/OmniGraffle*.app 2>/dev/null | head -1"
		end try
	end if
	if foundPath is "" then
		try
			set foundPath to do shell script "ls -d ~/Applications/OmniGraffle*.app 2>/dev/null | head -1"
		end try
	end if
	if foundPath is "" then
		error "OmniGraffle.app not found via Spotlight or in /Applications or ~/Applications. Report this as a blocker rather than falling back to a different tool."
	end if
	return foundPath
end resolveAppPath

on applicationInfo()
	set appPath to my resolveAppPath()
	set bundleID to ""
	set shortVersion to ""
	set buildVersion to ""
	try
		set bundleID to do shell script "/usr/libexec/PlistBuddy -c \"Print :CFBundleIdentifier\" " & quoted form of (appPath & "/Contents/Info.plist")
	end try
	try
		set shortVersion to do shell script "/usr/libexec/PlistBuddy -c \"Print :CFBundleShortVersionString\" " & quoted form of (appPath & "/Contents/Info.plist")
	end try
	try
		set buildVersion to do shell script "/usr/libexec/PlistBuddy -c \"Print :CFBundleVersion\" " & quoted form of (appPath & "/Contents/Info.plist")
	end try

	set sdefDump to ""
	try
		set sdefDump to do shell script "sdef " & quoted form of appPath & " 2>/dev/null"
	end try

	set capabilities to {}
	repeat with candidate in {"open", "save", "close", "export", "document", "canvas", "layer", "graphic", "evaluate javascript"}
		if sdefDump contains (candidate as string) then
			set end of capabilities to (candidate as string)
		end if
	end repeat

	set capsJSON to "["
	repeat with i from 1 to count of capabilities
		set capsJSON to capsJSON & "\"" & (item i of capabilities) & "\""
		if i < (count of capabilities) then set capsJSON to capsJSON & ", "
	end repeat
	set capsJSON to capsJSON & "]"

	return "{\"app_path\": \"" & my jsonEscape(appPath) & "\", \"bundle_id\": \"" & my jsonEscape(bundleID) & "\", \"short_version\": \"" & my jsonEscape(shortVersion) & "\", \"build_version\": \"" & my jsonEscape(buildVersion) & "\", \"sdef_confirmed_capabilities\": " & capsJSON & "}"
end applicationInfo

-- --------------------------------------------------------------------------
-- Document lifecycle
-- --------------------------------------------------------------------------

on openDocument(thePath)
	set appPath to my resolveAppPath()
	tell application appPath
		activate
		set theDoc to open POSIX file thePath
	end tell
	return "{\"opened\": \"" & my jsonEscape(thePath) & "\"}"
end openDocument

on createDocument()
	set appPath to my resolveAppPath()
	tell application appPath
		activate
		set theDoc to make new document
	end tell
	return "{\"created\": true}"
end createDocument

on saveCopy(thePath, outputPath)
	set appPath to my resolveAppPath()
	tell application appPath
		set theDoc to open POSIX file thePath
		save theDoc in POSIX file outputPath
	end tell
	return "{\"source\": \"" & my jsonEscape(thePath) & "\", \"output\": \"" & my jsonEscape(outputPath) & "\"}"
end saveCopy

on closeDocument(thePath)
	set appPath to my resolveAppPath()
	set fileName to do shell script "basename " & quoted form of thePath
	tell application appPath
		repeat with d in documents
			if (name of d contains fileName) then
				close d saving no
			end if
		end repeat
	end tell
	return "{\"closed\": \"" & my jsonEscape(thePath) & "\"}"
end closeDocument

on reopenDocument(thePath)
	my closeDocument(thePath)
	delay 0.5
	return my openDocument(thePath)
end reopenDocument

on validateOpen(thePath)
	-- Confirmed at runtime (not just compile time) that "count of canvases of
	-- theDoc" against a variable tell target can fail with a coercion error
	-- ("Can't make |canvases| of document id ... into type reference") even
	-- though it compiles fine - so this, too, goes through runInAppLiteral,
	-- reading the count via Omni Automation JS instead of an AppleScript
	-- element reference.
	set appPath to my resolveAppPath()
	set body to {}
	set end of body to "set theDoc to open POSIX file " & my asStringLiteral(thePath)
	set end of body to "set canvasCount to (evaluate javascript " & my asStringLiteral("document.portfolio.canvases.length") & ")"
	set end of body to "close theDoc saving no"
	set end of body to "return canvasCount"
	try
		set canvasCount to my runInAppLiteral(appPath, body)
		return "{\"path\": \"" & my jsonEscape(thePath) & "\", \"opens_cleanly\": true, \"canvas_count\": " & canvasCount & "}"
	on error errMsg
		return "{\"path\": \"" & my jsonEscape(thePath) & "\", \"opens_cleanly\": false, \"error\": \"" & my jsonEscape(errMsg) & "\"}"
	end try
end validateOpen

-- --------------------------------------------------------------------------
-- Import / export
-- --------------------------------------------------------------------------

on importSVG(svgPath, outputPath)
	-- OmniGraffle's SVG import populates the canvas asynchronously after the
	-- "open" call returns - saving immediately can race ahead of that and
	-- silently produce an empty canvas (confirmed empirically: without a
	-- settle delay, the saved document's GraphicsList came back with 0
	-- graphics even though the SVG contained several). Wait briefly, then
	-- read the actual graphic count via Omni Automation JavaScript (not via
	-- an indexed AppleScript reference like "canvas 1 of theDoc" - that
	-- specific form requires the app's dictionary to be resolvable at
	-- compile time against a literal tell target, which a variable holding
	-- the resolved app path cannot satisfy; "evaluate javascript" has the
	-- same requirement, which is exactly why this whole body runs through
	-- runInAppLiteral/`run script` instead of a plain `tell application
	-- appPath` block) so the result is honestly reported, not assumed.
	set appPath to my resolveAppPath()
	set body to {}
	set end of body to "activate"
	set end of body to "set theDoc to open POSIX file " & my asStringLiteral(svgPath)
	set end of body to "delay 2"
	set end of body to "set finalCount to (evaluate javascript " & my asStringLiteral("document.portfolio.canvases[0].graphics.length") & ")"
	set end of body to "save theDoc in POSIX file " & my asStringLiteral(outputPath)
	set end of body to "close theDoc saving no"
	set end of body to "return finalCount"

	try
		set finalCount to my runInAppLiteral(appPath, body)
	on error errMsg
		error "import-svg failed: " & errMsg
	end try
	return "{\"source\": \"" & my jsonEscape(svgPath) & "\", \"output\": \"" & my jsonEscape(outputPath) & "\", \"graphic_count_at_save\": " & finalCount & "}"
end importSVG

-- Import several SVGs into ONE document, each on its own canvas, named after
-- its source file. Confirmed working pattern (OmniGraffle 7.25.3): open each
-- SVG as its own single-canvas document, rename that canvas, then use the
-- Standard Suite "duplicate ... to end of canvases of <targetDoc>" command to
-- copy the canvas into the running combined document and close the source.
-- This uses indexed "canvas 1 of X" references throughout, so - per the
-- compile-time note above - the whole sequence runs through runInAppLiteral.
on combineSVGs(svgPaths, outputPath)
	if (count of svgPaths) is 0 then
		error "combine-svgs needs at least one source SVG path"
	end if
	set appPath to my resolveAppPath()
	set body to {}
	set end of body to "set targetDoc to missing value"
	repeat with i from 1 to count of svgPaths
		set svgP to item i of svgPaths
		set baseName to my baseNameNoExt(svgP)
		if i = 1 then
			set end of body to "set targetDoc to open POSIX file " & my asStringLiteral(svgP)
			set end of body to "delay 2"
			set end of body to "set name of canvas 1 of targetDoc to " & my asStringLiteral(baseName)
		else
			set end of body to "set srcDoc to open POSIX file " & my asStringLiteral(svgP)
			set end of body to "delay 2"
			set end of body to "set name of canvas 1 of srcDoc to " & my asStringLiteral(baseName)
			set end of body to "duplicate canvas 1 of srcDoc to end of canvases of targetDoc"
			set end of body to "close srcDoc saving no"
		end if
	end repeat
	set end of body to "save targetDoc in POSIX file " & my asStringLiteral(outputPath)
	set end of body to "set finalCanvasCount to count of canvases of targetDoc"
	set end of body to "close targetDoc saving no"
	set end of body to "return finalCanvasCount"

	try
		set finalCount to my runInAppLiteral(appPath, body)
	on error errMsg
		error "combine-svgs failed: " & errMsg
	end try
	return "{\"output\": \"" & my jsonEscape(outputPath) & "\", \"source_count\": " & (count of svgPaths) & ", \"canvas_count\": " & finalCount & "}"
end combineSVGs

on baseNameNoExt(thePath)
	return do shell script "basename " & quoted form of thePath & " | sed 's/\\.[^.]*$//'"
end baseNameNoExt

on exportDocument(thePath, outputPath, theFormat)
	set appPath to my resolveAppPath()
	tell application appPath
		set theDoc to open POSIX file thePath
		save theDoc in POSIX file outputPath as theFormat
		close theDoc saving no
	end tell
	return "{\"source\": \"" & my jsonEscape(thePath) & "\", \"output\": \"" & my jsonEscape(outputPath) & "\", \"format\": \"" & theFormat & "\"}"
end exportDocument

-- --------------------------------------------------------------------------
-- Shared helper: run a body of AppleScript statements inside a
-- "tell application <literal appPath>" block, compiled fresh at call time
-- via `run script`.
--
-- Why this exists: two kinds of syntax need the app's scripting dictionary
-- to be resolvable AT COMPILE TIME against a LITERAL tell target, and fail
-- to even parse against a variable (confirmed empirically against
-- OmniGraffle 7.25.3):
--   1. Custom multi-word commands, e.g. "evaluate javascript ...".
--   2. Indexed references to an app-specific element class, e.g.
--      "canvas 1 of theDoc" (as opposed to a plain plural collection like
--      "canvases of theDoc" or "repeat with x in documents", both of which
--      compile fine even against a variable tell target).
-- Since this bridge resolves OmniGraffle's path dynamically (never a
-- hardcoded app name - see resolveAppPath), any operation that needs either
-- of the above must go through this helper: it builds a small standalone
-- script with the resolved path baked in as a string literal, and lets
-- `run script` compile it at the moment it actually runs, when the literal
-- is known. Every other operation in this file (open/save/close/make/count)
-- is plain AppleScript vocabulary and works fine with a variable tell target,
-- so it doesn't need this indirection.
-- --------------------------------------------------------------------------

on runInAppLiteral(appPath, bodyLines)
	set asSource to "tell application " & my asStringLiteral(appPath) & linefeed
	repeat with ln in bodyLines
		set asSource to asSource & ln & linefeed
	end repeat
	set asSource to asSource & "end tell"
	try
		return run script asSource
	on error errMsg number errNum
		error "run script failed - operation likely uses vocabulary this OmniGraffle version/dictionary does not define: " & errMsg number errNum
	end try
end runInAppLiteral

-- --------------------------------------------------------------------------
-- Native inventory via Omni Automation JavaScript (evaluate javascript),
-- used when the AppleScript dictionary alone can't walk the graphic tree.
-- Only attempted if application-info confirmed "evaluate javascript" is
-- available for the installed version.
-- --------------------------------------------------------------------------

on inventoryNative(thePath)
	set appPath to my resolveAppPath()
	set jsSnippet to "(function() {
	  var doc = document;
	  var out = {canvases: []};
	  var canvasList = doc.portfolio.canvases;
	  for (var i = 0; i < canvasList.length; i++) {
	    var c = canvasList[i];
	    out.canvases.push({name: c.name, graphicCount: c.graphics.length});
	  }
	  return JSON.stringify(out);
	})();"

	set body to {}
	set end of body to "set theDoc to open POSIX file " & my asStringLiteral(thePath)
	set end of body to "try"
	set end of body to "set jsonResult to evaluate javascript " & my asStringLiteral(jsSnippet)
	set end of body to "on error errMsg"
	set end of body to "close theDoc saving no"
	set end of body to "error errMsg"
	set end of body to "end try"
	set end of body to "close theDoc saving no"
	set end of body to "return jsonResult"

	try
		return my runInAppLiteral(appPath, body)
	on error errMsg
		error "evaluate javascript failed, or is not supported by this OmniGraffle version/dictionary: " & errMsg
	end try
end inventoryNative

-- --------------------------------------------------------------------------
-- Utility
-- --------------------------------------------------------------------------

-- Escapes theText for safe embedding as an AppleScript double-quoted string
-- literal (used when building source text for `run script` - see
-- inventoryNative above). Only backslash and double-quote need escaping in an
-- AppleScript string literal; unlike JSON, AppleScript has no \n escape, so a
-- literal newline in theText is left as an actual newline inside the quotes,
-- which AppleScript accepts.
on asStringLiteral(theText)
	set t to my replaceText(theText, "\\", "\\\\")
	set t to my replaceText(t, "\"", "\\\"")
	return "\"" & t & "\""
end asStringLiteral

on jsonEscape(theText)
	set theText to my replaceText(theText, "\\", "\\\\")
	set theText to my replaceText(theText, "\"", "\\\"")
	set theText to my replaceText(theText, return, "\\n")
	set theText to my replaceText(theText, linefeed, "\\n")
	return theText
end jsonEscape

on replaceText(theText, findText, replaceText)
	set AppleScript's text item delimiters to findText
	set theItems to text items of theText
	set AppleScript's text item delimiters to replaceText
	set theResult to theItems as text
	set AppleScript's text item delimiters to ""
	return theResult
end replaceText
