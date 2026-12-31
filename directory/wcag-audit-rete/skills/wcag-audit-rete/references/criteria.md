# WCAG 2.2 criteria table

One row per check. Every WCAG 2.2 success criterion has at least one row, and a field can have two: a link with no name fails both 2.4.4 and 4.1.2.
Distinct success criteria: Level A 31, up to AA 55, up to AAA 86.
A row is in scope when its level is at or below the target level (A < AA < AAA).

Method: `auto` = the scanner's count is final; `review` = the scanner only finds candidates, so the field is tested only once you record a reviewed value; `manual` = only your review supplies it.

| SC | Criterion | Level | Field | Method | How to fix |
|---|---|---|---|---|---|
| 1.1.1 | Non-text content | A | `images_missing_alt` | auto | Add meaningful alt text; use alt="" for purely decorative images. |
| 1.1.1 | Non-text content | A | `alt_text_not_meaningful` | manual | Rewrite alt text to say what the image conveys; use alt="" only for decoration. |
| 1.2.1 | Audio-only (prerecorded) | A | `audio_only_without_transcript` | manual | Publish a full text transcript next to each audio player or podcast episode. |
| 1.2.1 | Video-only (prerecorded) | A | `video_only_without_alternative` | manual | Add a text description or an audio track that conveys the silent video. |
| 1.2.2 | Captions (prerecorded) | A | `prerecorded_video_without_captions` | manual | Add accurate synchronized captions (<track kind="captions"> or edited, not auto-only, captions on the hosted player). |
| 1.2.3 | Audio description or media alternative (prerecorded) | A | `prerecorded_video_without_ad_or_alternative` | manual | Add an audio-described version or a full descriptive transcript. |
| 1.3.1 | Info and relationships | A | `form_fields_without_label` | auto | Associate a visible <label for> (or aria-labelledby) with every field; placeholders are not labels. |
| 1.3.1 | Info and relationships | A | `structure_not_programmatic` | manual | Use real <h1>-<h6>, <ul>/<ol>, <table> with <th>, and <fieldset>/<legend> for visual structure. |
| 1.3.2 | Meaningful sequence | A | `reading_order_failures` | manual | Order the DOM to match the visual reading order; don't reorder with CSS alone. |
| 1.3.3 | Sensory characteristics | A | `sensory_only_instructions` | manual | Name the control or section in instructions, not just 'the round button' or 'on the right'. |
| 1.4.1 | Use of color | A | `color_only_indicators` | manual | Pair color with text, icons, patterns or underlines. |
| 1.4.2 | Audio control | A | `autoplay_audio_without_control` | review | Do not autoplay sound; or start muted, or put a pause/stop control at the start of the page. |
| 2.1.1 | Keyboard | A | `keyboard_inaccessible_controls` | review | Use native <button>/<a href>, or add tabindex="0" and Enter/Space handlers. |
| 2.1.2 | No keyboard trap | A | `keyboard_traps` | manual | Make Tab, Shift+Tab and Escape leave every widget, including embedded players and modals. |
| 2.1.4 | Character key shortcuts | A | `single_key_shortcuts_without_control` | manual | Let users turn off or remap single-key shortcuts, or require a modifier key. |
| 2.2.1 | Timing adjustable | A | `time_limits_without_control` | review | Warn before time-outs and let users extend (at least 10 times) or turn off the limit; avoid meta refresh. |
| 2.2.2 | Pause, stop, hide | A | `auto_moving_content_without_pause` | review | Add a visible pause control to background video, carousels and animations over 5 s. |
| 2.3.1 | Three flashes or below threshold | A | `flashing_content_over_threshold` | manual | Remove flashes faster than three per second, or keep them below the general and red flash thresholds. |
| 2.4.1 | Bypass blocks | A | `missing_bypass_mechanism` | auto | Add a 'Skip to content' link and a <main> landmark. |
| 2.4.2 | Page titled | A | `page_missing_title` | auto | Give each page a unique, descriptive <title>. |
| 2.4.2 | Page titled | A | `page_title_not_descriptive` | manual | Rewrite the <title> so it names the page's topic first, then the site. |
| 2.4.3 | Focus order | A | `focus_order_failures` | manual | Remove positive tabindex values and keep DOM order logical; move focus into opened dialogs and back on close. |
| 2.4.4 | Link purpose (in context) | A | `links_without_accessible_name` | auto | Give icon/image links text via alt, aria-label or visually hidden text. |
| 2.4.4 | Link purpose (in context) | A | `link_purpose_unclear` | manual | Say where the link goes ('Read the refund policy', not 'Click here'), or tie it to its heading with aria-describedby. |
| 2.5.1 | Pointer gestures | A | `path_gestures_without_alternative` | manual | Offer buttons (e.g. +/- for zoom, arrows for carousels) alongside swipe or pinch gestures. |
| 2.5.2 | Pointer cancellation | A | `down_event_activation` | manual | Trigger actions on click/pointerup, not mousedown/pointerdown. |
| 2.5.3 | Label in name | A | `label_not_in_accessible_name` | review | Make aria-label start with (or include) the visible label text, or drop aria-label. |
| 2.5.4 | Motion actuation | A | `motion_actuation_without_alternative` | manual | Provide a button alternative to shake/tilt actions and a setting to disable motion input. |
| 3.1.1 | Language of page | A | `page_missing_lang` | auto | Set <html lang=".."> to the page language. |
| 3.1.1 | Language of page | A | `page_lang_incorrect` | manual | Correct <html lang=".."> so it matches the language the page is written in. |
| 3.2.1 | On focus | A | `context_change_on_focus` | manual | Don't open windows, submit forms or move focus when an element merely receives focus. |
| 3.2.2 | On input | A | `context_change_on_input` | manual | Don't navigate or submit on select/checkbox change; use an explicit submit button. |
| 3.2.6 | Consistent help | A | `inconsistent_help_location` | manual | Keep contact/help links in the same place and order on every page. |
| 3.3.1 | Error identification | A | `errors_not_identified_in_text` | manual | Show a text error message next to the field and link it with aria-describedby. |
| 3.3.2 | Labels or instructions | A | `inputs_without_instructions` | manual | State required fields and formats (e.g. date format) in visible text. |
| 3.3.7 | Redundant entry | A | `redundant_entry_required` | manual | Auto-fill previously entered information or offer 'same as above'. |
| 4.1.2 | Name, role, value | A | `controls_without_accessible_name` | auto | Name icon buttons, custom player controls and iframes (title attribute). |
| 4.1.2 | Name, role, value | A | `form_fields_without_accessible_name` | auto | Give every field a <label for>, aria-labelledby or aria-label so assistive technology can announce it. |
| 4.1.2 | Name, role, value | A | `links_without_accessible_name` | auto | Give icon/image links text via alt, aria-label or visually hidden text. |
| 4.1.2 | Name, role, value | A | `custom_control_state_not_exposed` | manual | Expose state with aria-expanded, aria-selected, aria-checked, aria-pressed or native elements. |
| 1.2.4 | Captions (live) | AA | `live_video_without_captions` | manual | Provide real-time (CART or live-caption) captions for live streams. |
| 1.2.5 | Audio description (prerecorded) | AA | `prerecorded_video_without_audio_description` | manual | Add a <track kind="descriptions">, a described version, or narrate key visuals in the main audio. |
| 1.3.4 | Orientation | AA | `orientation_locked` | manual | Remove orientation locks so the page works in portrait and landscape. |
| 1.3.5 | Identify input purpose | AA | `inputs_missing_autocomplete` | review | Add autocomplete tokens (name, email, tel, street-address, ...) to personal-data fields. |
| 1.4.3 | Contrast (minimum) | AA | `text_contrast_failures` | auto | Raise text contrast to 4.5:1 (3:1 for large text). |
| 1.4.4 | Resize text | AA | `viewport_zoom_disabled` | auto | Remove user-scalable=no and any maximum-scale below 2 from the viewport meta tag. |
| 1.4.4 | Resize text | AA | `text_resize_failures` | manual | Use relative units and flexible containers so nothing is cut off, overlaps or disappears at 200% zoom. |
| 1.4.5 | Images of text | AA | `images_of_text` | manual | Replace images of text with styled HTML text. |
| 1.4.10 | Reflow | AA | `reflow_failures` | manual | Use responsive layout so content fits 320 CSS px without horizontal scrolling. |
| 1.4.11 | Non-text contrast | AA | `non_text_contrast_failures` | manual | Give UI component borders, focus rings and meaningful icons 3:1 contrast. |
| 1.4.12 | Text spacing | AA | `text_spacing_failures` | manual | Avoid fixed heights and overflow:hidden on text containers so increased spacing doesn't clip text. |
| 1.4.13 | Content on hover or focus | AA | `hover_content_failures` | manual | Make tooltips/popovers dismissible with Escape, hoverable, and persistent until dismissed. |
| 2.4.5 | Multiple ways | AA | `missing_multiple_ways` | manual | Offer at least two of: site search, site map, navigation menu, related links. |
| 2.4.6 | Headings and labels | AA | `empty_headings` | auto | Remove empty headings or give them descriptive text. |
| 2.4.6 | Headings and labels | AA | `headings_labels_not_descriptive` | manual | Rewrite vague headings and labels so each describes its section or field. |
| 2.4.7 | Focus visible | AA | `focus_not_visible` | manual | Never remove outlines without a visible :focus-visible replacement. |
| 2.4.11 | Focus not obscured (minimum) | AA | `focus_obscured` | manual | Keep sticky headers, cookie banners and chat widgets from covering the focused element (scroll-padding). |
| 2.5.7 | Dragging movements | AA | `drag_without_single_pointer_alternative` | manual | Provide click/tap alternatives to drag-and-drop and sliders (buttons, inputs). |
| 2.5.8 | Target size (minimum) | AA | `targets_below_24px` | auto | Make targets at least 24x24 CSS px or space them 24 px apart. |
| 3.1.2 | Language of parts | AA | `language_of_parts_missing` | manual | Add lang attributes to passages in another language. |
| 3.2.3 | Consistent navigation | AA | `inconsistent_navigation` | manual | Keep shared navigation in the same order on every page. |
| 3.2.4 | Consistent identification | AA | `inconsistent_identification` | manual | Use the same labels and icons for the same function across pages. |
| 3.3.3 | Error suggestion | AA | `errors_without_suggestion` | manual | Tell users how to fix the error (expected format, valid values). |
| 3.3.4 | Error prevention (legal, financial, data) | AA | `no_error_prevention_on_commitments` | manual | Add a review/confirm step, an undo, or validation before legal, financial or data submissions. |
| 3.3.8 | Accessible authentication (minimum) | AA | `auth_cognitive_test_without_alternative` | manual | Allow paste/password managers, passkeys or email links instead of puzzles and recall tests. |
| 4.1.3 | Status messages | AA | `status_messages_not_announced` | manual | Put status and result messages in role="status"/aria-live regions. |
| 1.2.6 | Sign language (prerecorded) | AAA | `prerecorded_video_without_sign_language` | manual | Provide a sign-language-interpreted version of prerecorded video. |
| 1.2.7 | Extended audio description (prerecorded) | AAA | `extended_audio_description_missing` | manual | Provide an extended-described version that pauses the video for descriptions. |
| 1.2.8 | Media alternative (prerecorded) | AAA | `prerecorded_video_without_media_alternative` | manual | Publish a full text alternative (script with descriptions) for each video. |
| 1.2.9 | Audio-only (live) | AAA | `live_audio_without_alternative` | manual | Provide real-time text (e.g. live captions/CART) for live audio-only streams. |
| 1.3.6 | Identify purpose | AAA | `purpose_not_identified` | manual | Use landmarks, autocomplete and ARIA so purpose of regions and icons can be determined. |
| 1.4.6 | Contrast (enhanced) | AAA | `enhanced_contrast_failures` | auto | Raise text contrast to 7:1 (4.5:1 for large text). |
| 1.4.7 | Low or no background audio | AAA | `background_audio_too_loud` | manual | Mix background audio 20 dB below speech, or offer a way to turn it off. |
| 1.4.8 | Visual presentation | AAA | `visual_presentation_failures` | manual | Allow user colors, limit line width to 80 characters, avoid justified text, use 1.5 line spacing. |
| 1.4.9 | Images of text (no exception) | AAA | `images_of_text_any` | manual | Replace all non-logo images of text with real text. |
| 2.1.3 | Keyboard (no exception) | AAA | `keyboard_no_exception_failures` | manual | Make every function, including drawing or path input, operable by keyboard. |
| 2.2.3 | No timing | AAA | `time_limits_present` | manual | Remove time limits from non-real-time activities. |
| 2.2.4 | Interruptions | AAA | `interruptions_not_postponable` | manual | Let users postpone or turn off non-emergency updates and pop-ups. |
| 2.2.5 | Re-authenticating | AAA | `data_lost_on_reauthentication` | manual | Preserve form data across session expiry and re-login. |
| 2.2.6 | Timeouts | AAA | `timeout_data_loss_not_warned` | manual | Warn users how long inactivity can last before data is lost, or keep data for 20 hours. |
| 2.3.2 | Three flashes | AAA | `any_flashing_content` | manual | Remove all content that flashes more than three times per second. |
| 2.3.3 | Animation from interactions | AAA | `motion_animation_not_disableable` | manual | Honour prefers-reduced-motion and offer a setting to turn off interaction animations. |
| 2.4.8 | Location | AAA | `location_not_indicated` | manual | Add breadcrumbs or mark the current page in navigation (aria-current). |
| 2.4.9 | Link purpose (link only) | AAA | `links_ambiguous_out_of_context` | manual | Make link text self-describing ('Read the 2025 report', not 'Read more'). |
| 2.4.10 | Section headings | AAA | `sections_without_headings` | manual | Add headings to each content section. |
| 2.4.12 | Focus not obscured (enhanced) | AAA | `focus_partially_obscured` | manual | Ensure no part of the focused element is covered by sticky content. |
| 2.4.13 | Focus appearance | AAA | `focus_indicator_too_weak` | manual | Use a focus outline of at least 2 CSS px with 3:1 contrast against the unfocused state. |
| 2.5.5 | Target size (enhanced) | AAA | `targets_below_44px` | auto | Make targets at least 44x44 CSS px. |
| 2.5.6 | Concurrent input mechanisms | AAA | `input_modality_restricted` | manual | Don't block touch, mouse, keyboard or stylus input switching. |
| 3.1.3 | Unusual words | AAA | `unusual_words_undefined` | manual | Link jargon to a glossary or define it inline. |
| 3.1.4 | Abbreviations | AAA | `abbreviations_unexpanded` | manual | Expand abbreviations on first use or link them to a glossary. |
| 3.1.5 | Reading level | AAA | `reading_level_too_high` | manual | Offer a plain-language summary or version. |
| 3.1.6 | Pronunciation | AAA | `ambiguous_pronunciation` | manual | Give pronunciation where meaning depends on it (e.g. ruby text or glossary). |
| 3.2.5 | Change on request | AAA | `unrequested_context_change` | manual | Change context only on explicit user action, or offer a setting to stop automatic changes. |
| 3.3.5 | Help | AAA | `context_help_missing` | manual | Add field-level help text or links for complex inputs. |
| 3.3.6 | Error prevention (all) | AAA | `no_error_prevention_all_submissions` | manual | Add review, confirm or undo to every form submission. |
| 3.3.9 | Accessible authentication (enhanced) | AAA | `auth_cognitive_test_any` | manual | Offer passkeys, email links or password-manager-friendly login with no recognition tests. |
