"""Single source of truth for the WCAG 2.2 criteria this skill audits.

Every WCAG 2.2 success criterion at Level A, AA and AAA has at least one row, so
an audit can only be complete (and CONFORMANT possible) when all of them were
checked. Imported by build_rules.py (rule YAML), merge_facts.py (completeness)
and build_report.py (report rows). Edit here, then rebuild and re-save rules.

method:
  auto    wcag_scan.js measures it; its count is final (a reviewed finding may still override it).
  review  wcag_scan.js only finds candidates; the field counts as tested only when
          findings.json gives the reviewed value.
  manual  the scanner can't see it; only findings.json can supply it.
"""

RANK = {"A": 1, "AA": 2, "AAA": 3}
TOTAL_SC = {"A": 31, "AA": 55, "AAA": 86}  # distinct WCAG 2.2 success criteria up to each level

# (sc, short name, level, fact field, method, policy sentence in plain words)
CRITERIA = [
 # ---- Level A -------------------------------------------------------------
 ("1.1.1","Non-text content","A","images_missing_alt","auto","Every informative image must have a text alternative, so images_missing_alt must be 0."),
 ("1.1.1","Non-text content","A","alt_text_not_meaningful","manual","Text alternatives must convey the image's purpose, and decorative images must use empty alt, so alt_text_not_meaningful must be 0."),
 ("1.2.1","Audio-only (prerecorded)","A","audio_only_without_transcript","manual","Every prerecorded audio-only file must have a transcript, so audio_only_without_transcript must be 0."),
 ("1.2.1","Video-only (prerecorded)","A","video_only_without_alternative","manual","Every prerecorded video-only file (no soundtrack) must have a text or audio alternative, so video_only_without_alternative must be 0."),
 ("1.2.2","Captions (prerecorded)","A","prerecorded_video_without_captions","manual","Every prerecorded video with sound must have synchronized captions, so prerecorded_video_without_captions must be 0."),
 ("1.2.3","Audio description or media alternative (prerecorded)","A","prerecorded_video_without_ad_or_alternative","manual","Every prerecorded video must have audio description or a full text media alternative, so prerecorded_video_without_ad_or_alternative must be 0."),
 ("1.3.1","Info and relationships","A","form_fields_without_label","auto","Every form field must have a programmatically associated label, so form_fields_without_label must be 0."),
 ("1.3.1","Info and relationships","A","structure_not_programmatic","manual","Headings, lists, tables and groups that look structured must be marked up as such, so structure_not_programmatic must be 0."),
 ("1.3.2","Meaningful sequence","A","reading_order_failures","manual","The reading order in the code must keep the content's meaning, so reading_order_failures must be 0."),
 ("1.3.3","Sensory characteristics","A","sensory_only_instructions","manual","Instructions must not rely only on shape, color, size, location or sound, so sensory_only_instructions must be 0."),
 ("1.4.1","Use of color","A","color_only_indicators","manual","Information must not be conveyed by color alone, so color_only_indicators must be 0."),
 ("1.4.2","Audio control","A","autoplay_audio_without_control","review","Audio that plays automatically for more than 3 seconds must be pausable or have independent volume control, so autoplay_audio_without_control must be 0."),
 ("2.1.1","Keyboard","A","keyboard_inaccessible_controls","review","All functionality must be operable by keyboard, so keyboard_inaccessible_controls must be 0."),
 ("2.1.2","No keyboard trap","A","keyboard_traps","manual","Keyboard focus must never be trapped in a component, so keyboard_traps must be 0."),
 ("2.1.4","Character key shortcuts","A","single_key_shortcuts_without_control","manual","Single-character keyboard shortcuts must be possible to turn off, remap, or limit to focus, so single_key_shortcuts_without_control must be 0."),
 ("2.2.1","Timing adjustable","A","time_limits_without_control","review","Time limits must be possible to turn off, adjust or extend, so time_limits_without_control must be 0."),
 ("2.2.2","Pause, stop, hide","A","auto_moving_content_without_pause","review","Moving, blinking or auto-updating content lasting over 5 seconds must be pausable, so auto_moving_content_without_pause must be 0."),
 ("2.3.1","Three flashes or below threshold","A","flashing_content_over_threshold","manual","Nothing may flash more than three times per second above the flash thresholds, so flashing_content_over_threshold must be 0."),
 ("2.4.1","Bypass blocks","A","missing_bypass_mechanism","auto","Pages must offer a way to skip repeated blocks (skip link or landmarks), so missing_bypass_mechanism must be 0."),
 ("2.4.2","Page titled","A","page_missing_title","auto","Every page must have a title, so page_missing_title must be 0."),
 ("2.4.2","Page titled","A","page_title_not_descriptive","manual","Each page title must describe the page's topic or purpose, so page_title_not_descriptive must be 0."),
 ("2.4.3","Focus order","A","focus_order_failures","manual","Keyboard focus must move in an order that keeps meaning and operability, so focus_order_failures must be 0."),
 ("2.4.4","Link purpose (in context)","A","links_without_accessible_name","auto","Every link must have an accessible name, so links_without_accessible_name must be 0."),
 ("2.4.4","Link purpose (in context)","A","link_purpose_unclear","manual","Each link's purpose must be clear from its text, or from its text and the sentence, list item, table cell or heading it belongs to, so link_purpose_unclear must be 0."),
 ("2.5.1","Pointer gestures","A","path_gestures_without_alternative","manual","Multipoint or path-based gestures must have a single-pointer alternative, so path_gestures_without_alternative must be 0."),
 ("2.5.2","Pointer cancellation","A","down_event_activation","manual","Single-pointer actions must not complete on the down-event without a way to abort or undo, so down_event_activation must be 0."),
 ("2.5.3","Label in name","A","label_not_in_accessible_name","review","A control's accessible name must contain its visible label text, so label_not_in_accessible_name must be 0."),
 ("2.5.4","Motion actuation","A","motion_actuation_without_alternative","manual","Functions triggered by device motion must have a UI alternative and be possible to disable, so motion_actuation_without_alternative must be 0."),
 ("3.1.1","Language of page","A","page_missing_lang","auto","Every page must declare its default human language, so page_missing_lang must be 0."),
 ("3.1.1","Language of page","A","page_lang_incorrect","manual","The declared language must match the main language of the page's text, so page_lang_incorrect must be 0."),
 ("3.2.1","On focus","A","context_change_on_focus","manual","Receiving focus must not change the context, so context_change_on_focus must be 0."),
 ("3.2.2","On input","A","context_change_on_input","manual","Changing a setting must not change the context unless the user was told beforehand, so context_change_on_input must be 0."),
 ("3.2.6","Consistent help","A","inconsistent_help_location","manual","Help mechanisms repeated across pages must appear in the same relative order, so inconsistent_help_location must be 0."),
 ("3.3.1","Error identification","A","errors_not_identified_in_text","manual","Detected input errors must be identified and described to the user in text, so errors_not_identified_in_text must be 0."),
 ("3.3.2","Labels or instructions","A","inputs_without_instructions","manual","Inputs must have labels or instructions, including required formats, so inputs_without_instructions must be 0."),
 ("3.3.7","Redundant entry","A","redundant_entry_required","manual","Information already entered in the same process must be auto-filled or selectable, so redundant_entry_required must be 0."),
 ("4.1.2","Name, role, value","A","controls_without_accessible_name","auto","Every button, widget and embedded frame must expose an accessible name and role, so controls_without_accessible_name must be 0."),
 ("4.1.2","Name, role, value","A","form_fields_without_accessible_name","auto","Every form field must expose an accessible name, so form_fields_without_accessible_name must be 0."),
 ("4.1.2","Name, role, value","A","links_without_accessible_name","auto","Every link must expose an accessible name, so links_without_accessible_name must be 0."),
 ("4.1.2","Name, role, value","A","custom_control_state_not_exposed","manual","Custom controls must expose their states and values (expanded, selected, checked) to assistive technology, so custom_control_state_not_exposed must be 0."),
 # ---- Level AA ------------------------------------------------------------
 ("1.2.4","Captions (live)","AA","live_video_without_captions","manual","Every live video with audio must have real-time captions, so live_video_without_captions must be 0."),
 ("1.2.5","Audio description (prerecorded)","AA","prerecorded_video_without_audio_description","manual","Every prerecorded video must have audio description of important visual content, so prerecorded_video_without_audio_description must be 0."),
 ("1.3.4","Orientation","AA","orientation_locked","manual","Content must not be locked to portrait or landscape unless essential, so orientation_locked must be 0."),
 ("1.3.5","Identify input purpose","AA","inputs_missing_autocomplete","review","Inputs that collect the user's own personal data must declare their purpose (autocomplete), so inputs_missing_autocomplete must be 0."),
 ("1.4.3","Contrast (minimum)","AA","text_contrast_failures","auto","Text must have a contrast ratio of at least 4.5:1 (3:1 for large text), so text_contrast_failures must be 0."),
 ("1.4.4","Resize text","AA","viewport_zoom_disabled","auto","The page must not block zoom up to 200 percent, so viewport_zoom_disabled must be 0."),
 ("1.4.4","Resize text","AA","text_resize_failures","manual","At 200 percent zoom no text or function may be cut off, overlap or disappear, so text_resize_failures must be 0."),
 ("1.4.5","Images of text","AA","images_of_text","manual","Text must be real text, not images of text, unless customizable or essential, so images_of_text must be 0."),
 ("1.4.10","Reflow","AA","reflow_failures","manual","Content must reflow at 320 CSS pixels wide without two-dimensional scrolling, so reflow_failures must be 0."),
 ("1.4.11","Non-text contrast","AA","non_text_contrast_failures","manual","UI components and meaningful graphics must have at least 3:1 contrast, so non_text_contrast_failures must be 0."),
 ("1.4.12","Text spacing","AA","text_spacing_failures","manual","No content may be lost when users increase line, paragraph, letter and word spacing, so text_spacing_failures must be 0."),
 ("1.4.13","Content on hover or focus","AA","hover_content_failures","manual","Content shown on hover or focus must be dismissible, hoverable and persistent, so hover_content_failures must be 0."),
 ("2.4.5","Multiple ways","AA","missing_multiple_ways","manual","There must be more than one way to find a page within the site, so missing_multiple_ways must be 0."),
 ("2.4.6","Headings and labels","AA","empty_headings","auto","Headings must describe their topic and must not be empty, so empty_headings must be 0."),
 ("2.4.6","Headings and labels","AA","headings_labels_not_descriptive","manual","Headings and labels must describe their topic or purpose, so headings_labels_not_descriptive must be 0."),
 ("2.4.7","Focus visible","AA","focus_not_visible","manual","Keyboard focus must always be visible, so focus_not_visible must be 0."),
 ("2.4.11","Focus not obscured (minimum)","AA","focus_obscured","manual","A focused component must not be entirely hidden by author content, so focus_obscured must be 0."),
 ("2.5.7","Dragging movements","AA","drag_without_single_pointer_alternative","manual","Dragging actions must have a single-pointer alternative, so drag_without_single_pointer_alternative must be 0."),
 ("2.5.8","Target size (minimum)","AA","targets_below_24px","auto","Pointer targets must be at least 24 by 24 CSS pixels or adequately spaced, so targets_below_24px must be 0."),
 ("3.1.2","Language of parts","AA","language_of_parts_missing","manual","Passages in another language must declare that language, so language_of_parts_missing must be 0."),
 ("3.2.3","Consistent navigation","AA","inconsistent_navigation","manual","Navigation repeated across pages must keep the same relative order, so inconsistent_navigation must be 0."),
 ("3.2.4","Consistent identification","AA","inconsistent_identification","manual","Components with the same function must be identified consistently, so inconsistent_identification must be 0."),
 ("3.3.3","Error suggestion","AA","errors_without_suggestion","manual","When an input error is detected and a correction is known, it must be suggested, so errors_without_suggestion must be 0."),
 ("3.3.4","Error prevention (legal, financial, data)","AA","no_error_prevention_on_commitments","manual","Legal, financial or data-changing submissions must be reversible, checked or confirmable, so no_error_prevention_on_commitments must be 0."),
 ("3.3.8","Accessible authentication (minimum)","AA","auth_cognitive_test_without_alternative","manual","Login must not require a cognitive function test without an alternative, so auth_cognitive_test_without_alternative must be 0."),
 ("4.1.3","Status messages","AA","status_messages_not_announced","manual","Status messages must be announced by assistive technology without moving focus, so status_messages_not_announced must be 0."),
 # ---- Level AAA -----------------------------------------------------------
 ("1.2.6","Sign language (prerecorded)","AAA","prerecorded_video_without_sign_language","manual","Every prerecorded video with audio must have sign language interpretation, so prerecorded_video_without_sign_language must be 0."),
 ("1.2.7","Extended audio description (prerecorded)","AAA","extended_audio_description_missing","manual","Where pauses are too short for audio description, extended audio description must be provided, so extended_audio_description_missing must be 0."),
 ("1.2.8","Media alternative (prerecorded)","AAA","prerecorded_video_without_media_alternative","manual","Every prerecorded video must have a full text media alternative, so prerecorded_video_without_media_alternative must be 0."),
 ("1.2.9","Audio-only (live)","AAA","live_audio_without_alternative","manual","Every live audio-only stream must have a real-time text alternative, so live_audio_without_alternative must be 0."),
 ("1.3.6","Identify purpose","AAA","purpose_not_identified","manual","The purpose of UI components, icons and regions must be programmatically determinable, so purpose_not_identified must be 0."),
 ("1.4.6","Contrast (enhanced)","AAA","enhanced_contrast_failures","auto","Text must have a contrast ratio of at least 7:1 (4.5:1 for large text), so enhanced_contrast_failures must be 0."),
 ("1.4.7","Low or no background audio","AAA","background_audio_too_loud","manual","Background sound under prerecorded speech must be at least 20 dB quieter or switchable off, so background_audio_too_loud must be 0."),
 ("1.4.8","Visual presentation","AAA","visual_presentation_failures","manual","Blocks of text must allow user colors, width up to 80 characters, no justification, 1.5 line spacing and 200 percent resize, so visual_presentation_failures must be 0."),
 ("1.4.9","Images of text (no exception)","AAA","images_of_text_any","manual","Images of text may be used only for decoration or where essential, so images_of_text_any must be 0."),
 ("2.1.3","Keyboard (no exception)","AAA","keyboard_no_exception_failures","manual","All functionality must be keyboard operable with no exceptions, so keyboard_no_exception_failures must be 0."),
 ("2.2.3","No timing","AAA","time_limits_present","manual","Timing must not be an essential part of any activity except live events, so time_limits_present must be 0."),
 ("2.2.4","Interruptions","AAA","interruptions_not_postponable","manual","Interruptions must be postponable or suppressible except emergencies, so interruptions_not_postponable must be 0."),
 ("2.2.5","Re-authenticating","AAA","data_lost_on_reauthentication","manual","After a session expires, users must be able to continue without losing data, so data_lost_on_reauthentication must be 0."),
 ("2.2.6","Timeouts","AAA","timeout_data_loss_not_warned","manual","Users must be warned of inactivity timeouts that cause data loss, so timeout_data_loss_not_warned must be 0."),
 ("2.3.2","Three flashes","AAA","any_flashing_content","manual","Nothing may flash more than three times per second, so any_flashing_content must be 0."),
 ("2.3.3","Animation from interactions","AAA","motion_animation_not_disableable","manual","Motion animation triggered by interaction must be possible to disable, so motion_animation_not_disableable must be 0."),
 ("2.4.8","Location","AAA","location_not_indicated","manual","Users must be told where they are within a set of pages, so location_not_indicated must be 0."),
 ("2.4.9","Link purpose (link only)","AAA","links_ambiguous_out_of_context","manual","Each link's purpose must be clear from its text alone, so links_ambiguous_out_of_context must be 0."),
 ("2.4.10","Section headings","AAA","sections_without_headings","manual","Content sections must be organized with headings, so sections_without_headings must be 0."),
 ("2.4.12","Focus not obscured (enhanced)","AAA","focus_partially_obscured","manual","No part of a focused component may be hidden by author content, so focus_partially_obscured must be 0."),
 ("2.4.13","Focus appearance","AAA","focus_indicator_too_weak","manual","Focus indicators must be at least as large as a 2 CSS pixel perimeter with 3:1 change in contrast, so focus_indicator_too_weak must be 0."),
 ("2.5.5","Target size (enhanced)","AAA","targets_below_44px","auto","Pointer targets must be at least 44 by 44 CSS pixels, so targets_below_44px must be 0."),
 ("2.5.6","Concurrent input mechanisms","AAA","input_modality_restricted","manual","Content must not restrict use of the input methods available on a platform, so input_modality_restricted must be 0."),
 ("3.1.3","Unusual words","AAA","unusual_words_undefined","manual","Jargon and idioms must have a way to find their definitions, so unusual_words_undefined must be 0."),
 ("3.1.4","Abbreviations","AAA","abbreviations_unexpanded","manual","Abbreviations must have a way to find their expanded form, so abbreviations_unexpanded must be 0."),
 ("3.1.5","Reading level","AAA","reading_level_too_high","manual","Text above lower secondary reading level must have a simpler version or supplement, so reading_level_too_high must be 0."),
 ("3.1.6","Pronunciation","AAA","ambiguous_pronunciation","manual","Words whose meaning depends on pronunciation must have a way to find it, so ambiguous_pronunciation must be 0."),
 ("3.2.5","Change on request","AAA","unrequested_context_change","manual","Context changes must happen only on user request or be possible to turn off, so unrequested_context_change must be 0."),
 ("3.3.5","Help","AAA","context_help_missing","manual","Context-sensitive help must be available, so context_help_missing must be 0."),
 ("3.3.6","Error prevention (all)","AAA","no_error_prevention_all_submissions","manual","Every submission must be reversible, checked or confirmable, so no_error_prevention_all_submissions must be 0."),
 ("3.3.9","Accessible authentication (enhanced)","AAA","auth_cognitive_test_any","manual","Login must not require any cognitive function test, including object or image recognition, so auth_cognitive_test_any must be 0."),
]

LEVEL_OF_RANK = {v: k for k, v in RANK.items()}
METHOD = {c[3]: c[4] for c in CRITERIA}


def in_scope(target_level):
    """Criteria rows audited at a target level (A, AA or AAA)."""
    r = RANK[target_level.upper()]
    return [c for c in CRITERIA if RANK[c[2]] <= r]


def _check():
    # One measured fact may fail more than one criterion (a link with no name
    # fails 2.4.4 and 4.1.2), but a criterion lists each fact once and a fact
    # is always measured the same way.
    pairs = [(c[0], c[3]) for c in CRITERIA]
    assert len(pairs) == len(set(pairs)), "criterion lists the same fact twice"
    fields = [c[3] for c in CRITERIA]
    for f in set(fields):
        assert len({c[4] for c in CRITERIA if c[3] == f}) == 1, f"{f}: mixed methods"
    for lvl, n in TOTAL_SC.items():
        got = len({c[0] for c in in_scope(lvl)})
        assert got == n, f"Level {lvl}: {got} distinct SCs, expected {n}"
    assert set(FIXES) == set(fields), set(fields) ^ set(FIXES)


# One-line remediation hints, used in the report's "How to fix" column.
FIXES = {
    "images_missing_alt": "Add meaningful alt text; use alt=\"\" for purely decorative images.",
    "alt_text_not_meaningful": "Rewrite alt text to say what the image conveys; use alt=\"\" only for decoration.",
    "audio_only_without_transcript": "Publish a full text transcript next to each audio player or podcast episode.",
    "video_only_without_alternative": "Add a text description or an audio track that conveys the silent video.",
    "prerecorded_video_without_captions": "Add accurate synchronized captions (<track kind=\"captions\"> or edited, not auto-only, captions on the hosted player).",
    "prerecorded_video_without_ad_or_alternative": "Add an audio-described version or a full descriptive transcript.",
    "form_fields_without_label": "Associate a visible <label for> (or aria-labelledby) with every field; placeholders are not labels.",
    "structure_not_programmatic": "Use real <h1>-<h6>, <ul>/<ol>, <table> with <th>, and <fieldset>/<legend> for visual structure.",
    "reading_order_failures": "Order the DOM to match the visual reading order; don't reorder with CSS alone.",
    "sensory_only_instructions": "Name the control or section in instructions, not just 'the round button' or 'on the right'.",
    "color_only_indicators": "Pair color with text, icons, patterns or underlines.",
    "autoplay_audio_without_control": "Do not autoplay sound; or start muted, or put a pause/stop control at the start of the page.",
    "keyboard_inaccessible_controls": "Use native <button>/<a href>, or add tabindex=\"0\" and Enter/Space handlers.",
    "keyboard_traps": "Make Tab, Shift+Tab and Escape leave every widget, including embedded players and modals.",
    "single_key_shortcuts_without_control": "Let users turn off or remap single-key shortcuts, or require a modifier key.",
    "time_limits_without_control": "Warn before time-outs and let users extend (at least 10 times) or turn off the limit; avoid meta refresh.",
    "auto_moving_content_without_pause": "Add a visible pause control to background video, carousels and animations over 5 s.",
    "flashing_content_over_threshold": "Remove flashes faster than three per second, or keep them below the general and red flash thresholds.",
    "missing_bypass_mechanism": "Add a 'Skip to content' link and a <main> landmark.",
    "page_missing_title": "Give each page a unique, descriptive <title>.",
    "page_title_not_descriptive": "Rewrite the <title> so it names the page's topic first, then the site.",
    "focus_order_failures": "Remove positive tabindex values and keep DOM order logical; move focus into opened dialogs and back on close.",
    "links_without_accessible_name": "Give icon/image links text via alt, aria-label or visually hidden text.",
    "link_purpose_unclear": "Say where the link goes ('Read the refund policy', not 'Click here'), or tie it to its heading with aria-describedby.",
    "path_gestures_without_alternative": "Offer buttons (e.g. +/- for zoom, arrows for carousels) alongside swipe or pinch gestures.",
    "down_event_activation": "Trigger actions on click/pointerup, not mousedown/pointerdown.",
    "label_not_in_accessible_name": "Make aria-label start with (or include) the visible label text, or drop aria-label.",
    "motion_actuation_without_alternative": "Provide a button alternative to shake/tilt actions and a setting to disable motion input.",
    "page_missing_lang": "Set <html lang=\"..\"> to the page language.",
    "page_lang_incorrect": "Correct <html lang=\"..\"> so it matches the language the page is written in.",
    "context_change_on_focus": "Don't open windows, submit forms or move focus when an element merely receives focus.",
    "context_change_on_input": "Don't navigate or submit on select/checkbox change; use an explicit submit button.",
    "inconsistent_help_location": "Keep contact/help links in the same place and order on every page.",
    "errors_not_identified_in_text": "Show a text error message next to the field and link it with aria-describedby.",
    "inputs_without_instructions": "State required fields and formats (e.g. date format) in visible text.",
    "redundant_entry_required": "Auto-fill previously entered information or offer 'same as above'.",
    "controls_without_accessible_name": "Name icon buttons, custom player controls and iframes (title attribute).",
    "form_fields_without_accessible_name": "Give every field a <label for>, aria-labelledby or aria-label so assistive technology can announce it.",
    "custom_control_state_not_exposed": "Expose state with aria-expanded, aria-selected, aria-checked, aria-pressed or native elements.",
    "live_video_without_captions": "Provide real-time (CART or live-caption) captions for live streams.",
    "prerecorded_video_without_audio_description": "Add a <track kind=\"descriptions\">, a described version, or narrate key visuals in the main audio.",
    "orientation_locked": "Remove orientation locks so the page works in portrait and landscape.",
    "inputs_missing_autocomplete": "Add autocomplete tokens (name, email, tel, street-address, ...) to personal-data fields.",
    "text_contrast_failures": "Raise text contrast to 4.5:1 (3:1 for large text).",
    "viewport_zoom_disabled": "Remove user-scalable=no and any maximum-scale below 2 from the viewport meta tag.",
    "text_resize_failures": "Use relative units and flexible containers so nothing is cut off, overlaps or disappears at 200% zoom.",
    "images_of_text": "Replace images of text with styled HTML text.",
    "reflow_failures": "Use responsive layout so content fits 320 CSS px without horizontal scrolling.",
    "non_text_contrast_failures": "Give UI component borders, focus rings and meaningful icons 3:1 contrast.",
    "text_spacing_failures": "Avoid fixed heights and overflow:hidden on text containers so increased spacing doesn't clip text.",
    "hover_content_failures": "Make tooltips/popovers dismissible with Escape, hoverable, and persistent until dismissed.",
    "missing_multiple_ways": "Offer at least two of: site search, site map, navigation menu, related links.",
    "empty_headings": "Remove empty headings or give them descriptive text.",
    "headings_labels_not_descriptive": "Rewrite vague headings and labels so each describes its section or field.",
    "focus_not_visible": "Never remove outlines without a visible :focus-visible replacement.",
    "focus_obscured": "Keep sticky headers, cookie banners and chat widgets from covering the focused element (scroll-padding).",
    "drag_without_single_pointer_alternative": "Provide click/tap alternatives to drag-and-drop and sliders (buttons, inputs).",
    "targets_below_24px": "Make targets at least 24x24 CSS px or space them 24 px apart.",
    "language_of_parts_missing": "Add lang attributes to passages in another language.",
    "inconsistent_navigation": "Keep shared navigation in the same order on every page.",
    "inconsistent_identification": "Use the same labels and icons for the same function across pages.",
    "errors_without_suggestion": "Tell users how to fix the error (expected format, valid values).",
    "no_error_prevention_on_commitments": "Add a review/confirm step, an undo, or validation before legal, financial or data submissions.",
    "auth_cognitive_test_without_alternative": "Allow paste/password managers, passkeys or email links instead of puzzles and recall tests.",
    "status_messages_not_announced": "Put status and result messages in role=\"status\"/aria-live regions.",
    "prerecorded_video_without_sign_language": "Provide a sign-language-interpreted version of prerecorded video.",
    "extended_audio_description_missing": "Provide an extended-described version that pauses the video for descriptions.",
    "prerecorded_video_without_media_alternative": "Publish a full text alternative (script with descriptions) for each video.",
    "live_audio_without_alternative": "Provide real-time text (e.g. live captions/CART) for live audio-only streams.",
    "purpose_not_identified": "Use landmarks, autocomplete and ARIA so purpose of regions and icons can be determined.",
    "enhanced_contrast_failures": "Raise text contrast to 7:1 (4.5:1 for large text).",
    "background_audio_too_loud": "Mix background audio 20 dB below speech, or offer a way to turn it off.",
    "visual_presentation_failures": "Allow user colors, limit line width to 80 characters, avoid justified text, use 1.5 line spacing.",
    "images_of_text_any": "Replace all non-logo images of text with real text.",
    "keyboard_no_exception_failures": "Make every function, including drawing or path input, operable by keyboard.",
    "time_limits_present": "Remove time limits from non-real-time activities.",
    "interruptions_not_postponable": "Let users postpone or turn off non-emergency updates and pop-ups.",
    "data_lost_on_reauthentication": "Preserve form data across session expiry and re-login.",
    "timeout_data_loss_not_warned": "Warn users how long inactivity can last before data is lost, or keep data for 20 hours.",
    "any_flashing_content": "Remove all content that flashes more than three times per second.",
    "motion_animation_not_disableable": "Honour prefers-reduced-motion and offer a setting to turn off interaction animations.",
    "location_not_indicated": "Add breadcrumbs or mark the current page in navigation (aria-current).",
    "links_ambiguous_out_of_context": "Make link text self-describing ('Read the 2025 report', not 'Read more').",
    "sections_without_headings": "Add headings to each content section.",
    "focus_partially_obscured": "Ensure no part of the focused element is covered by sticky content.",
    "focus_indicator_too_weak": "Use a focus outline of at least 2 CSS px with 3:1 contrast against the unfocused state.",
    "targets_below_44px": "Make targets at least 44x44 CSS px.",
    "input_modality_restricted": "Don't block touch, mouse, keyboard or stylus input switching.",
    "unusual_words_undefined": "Link jargon to a glossary or define it inline.",
    "abbreviations_unexpanded": "Expand abbreviations on first use or link them to a glossary.",
    "reading_level_too_high": "Offer a plain-language summary or version.",
    "ambiguous_pronunciation": "Give pronunciation where meaning depends on it (e.g. ruby text or glossary).",
    "unrequested_context_change": "Change context only on explicit user action, or offer a setting to stop automatic changes.",
    "context_help_missing": "Add field-level help text or links for complex inputs.",
    "no_error_prevention_all_submissions": "Add review, confirm or undo to every form submission.",
    "auth_cognitive_test_any": "Offer passkeys, email links or password-manager-friendly login with no recognition tests.",
}

if __name__ == "__main__":
    _check()
    print(f"OK: {len(CRITERIA)} rows; distinct SCs A={TOTAL_SC['A']} AA={TOTAL_SC['AA']} AAA={TOTAL_SC['AAA']}")
