# WCAG 2.2 audit policy (domain: wcag)

Plain-language restatement of WCAG 2.2 success criteria used by the wcag-audit-rete skill. Normative text: the W3C's WCAG 2.2 Recommendation. target_level_rank is 1 for Level A, 2 for AA, 3 for AAA; a criterion is audited when target_level_rank is at or above its level.

## Level A

- SC 1.1.1 Non-text content: Every informative image must have a text alternative, so images_missing_alt must be 0.
- SC 1.1.1 Non-text content: Text alternatives must convey the image's purpose, and decorative images must use empty alt, so alt_text_not_meaningful must be 0.
- SC 1.2.1 Audio-only (prerecorded): Every prerecorded audio-only file must have a transcript, so audio_only_without_transcript must be 0.
- SC 1.2.1 Video-only (prerecorded): Every prerecorded video-only file (no soundtrack) must have a text or audio alternative, so video_only_without_alternative must be 0.
- SC 1.2.2 Captions (prerecorded): Every prerecorded video with sound must have synchronized captions, so prerecorded_video_without_captions must be 0.
- SC 1.2.3 Audio description or media alternative (prerecorded): Every prerecorded video must have audio description or a full text media alternative, so prerecorded_video_without_ad_or_alternative must be 0.
- SC 1.3.1 Info and relationships: Every form field must have a programmatically associated label, so form_fields_without_label must be 0.
- SC 1.3.1 Info and relationships: Headings, lists, tables and groups that look structured must be marked up as such, so structure_not_programmatic must be 0.
- SC 1.3.2 Meaningful sequence: The reading order in the code must keep the content's meaning, so reading_order_failures must be 0.
- SC 1.3.3 Sensory characteristics: Instructions must not rely only on shape, color, size, location or sound, so sensory_only_instructions must be 0.
- SC 1.4.1 Use of color: Information must not be conveyed by color alone, so color_only_indicators must be 0.
- SC 1.4.2 Audio control: Audio that plays automatically for more than 3 seconds must be pausable or have independent volume control, so autoplay_audio_without_control must be 0.
- SC 2.1.1 Keyboard: All functionality must be operable by keyboard, so keyboard_inaccessible_controls must be 0.
- SC 2.1.2 No keyboard trap: Keyboard focus must never be trapped in a component, so keyboard_traps must be 0.
- SC 2.1.4 Character key shortcuts: Single-character keyboard shortcuts must be possible to turn off, remap, or limit to focus, so single_key_shortcuts_without_control must be 0.
- SC 2.2.1 Timing adjustable: Time limits must be possible to turn off, adjust or extend, so time_limits_without_control must be 0.
- SC 2.2.2 Pause, stop, hide: Moving, blinking or auto-updating content lasting over 5 seconds must be pausable, so auto_moving_content_without_pause must be 0.
- SC 2.3.1 Three flashes or below threshold: Nothing may flash more than three times per second above the flash thresholds, so flashing_content_over_threshold must be 0.
- SC 2.4.1 Bypass blocks: Pages must offer a way to skip repeated blocks (skip link or landmarks), so missing_bypass_mechanism must be 0.
- SC 2.4.2 Page titled: Every page must have a title, so page_missing_title must be 0.
- SC 2.4.2 Page titled: Each page title must describe the page's topic or purpose, so page_title_not_descriptive must be 0.
- SC 2.4.3 Focus order: Keyboard focus must move in an order that keeps meaning and operability, so focus_order_failures must be 0.
- SC 2.4.4 Link purpose (in context): Every link must have an accessible name, so links_without_accessible_name must be 0.
- SC 2.4.4 Link purpose (in context): Each link's purpose must be clear from its text, or from its text and the sentence, list item, table cell or heading it belongs to, so link_purpose_unclear must be 0.
- SC 2.5.1 Pointer gestures: Multipoint or path-based gestures must have a single-pointer alternative, so path_gestures_without_alternative must be 0.
- SC 2.5.2 Pointer cancellation: Single-pointer actions must not complete on the down-event without a way to abort or undo, so down_event_activation must be 0.
- SC 2.5.3 Label in name: A control's accessible name must contain its visible label text, so label_not_in_accessible_name must be 0.
- SC 2.5.4 Motion actuation: Functions triggered by device motion must have a UI alternative and be possible to disable, so motion_actuation_without_alternative must be 0.
- SC 3.1.1 Language of page: Every page must declare its default human language, so page_missing_lang must be 0.
- SC 3.1.1 Language of page: The declared language must match the main language of the page's text, so page_lang_incorrect must be 0.
- SC 3.2.1 On focus: Receiving focus must not change the context, so context_change_on_focus must be 0.
- SC 3.2.2 On input: Changing a setting must not change the context unless the user was told beforehand, so context_change_on_input must be 0.
- SC 3.2.6 Consistent help: Help mechanisms repeated across pages must appear in the same relative order, so inconsistent_help_location must be 0.
- SC 3.3.1 Error identification: Detected input errors must be identified and described to the user in text, so errors_not_identified_in_text must be 0.
- SC 3.3.2 Labels or instructions: Inputs must have labels or instructions, including required formats, so inputs_without_instructions must be 0.
- SC 3.3.7 Redundant entry: Information already entered in the same process must be auto-filled or selectable, so redundant_entry_required must be 0.
- SC 4.1.2 Name, role, value: Every button, widget and embedded frame must expose an accessible name and role, so controls_without_accessible_name must be 0.
- SC 4.1.2 Name, role, value: Every form field must expose an accessible name, so form_fields_without_accessible_name must be 0.
- SC 4.1.2 Name, role, value: Every link must expose an accessible name, so links_without_accessible_name must be 0.
- SC 4.1.2 Name, role, value: Custom controls must expose their states and values (expanded, selected, checked) to assistive technology, so custom_control_state_not_exposed must be 0.

## Level AA

- SC 1.2.4 Captions (live): Every live video with audio must have real-time captions, so live_video_without_captions must be 0.
- SC 1.2.5 Audio description (prerecorded): Every prerecorded video must have audio description of important visual content, so prerecorded_video_without_audio_description must be 0.
- SC 1.3.4 Orientation: Content must not be locked to portrait or landscape unless essential, so orientation_locked must be 0.
- SC 1.3.5 Identify input purpose: Inputs that collect the user's own personal data must declare their purpose (autocomplete), so inputs_missing_autocomplete must be 0.
- SC 1.4.3 Contrast (minimum): Text must have a contrast ratio of at least 4.5:1 (3:1 for large text), so text_contrast_failures must be 0.
- SC 1.4.4 Resize text: The page must not block zoom up to 200 percent, so viewport_zoom_disabled must be 0.
- SC 1.4.4 Resize text: At 200 percent zoom no text or function may be cut off, overlap or disappear, so text_resize_failures must be 0.
- SC 1.4.5 Images of text: Text must be real text, not images of text, unless customizable or essential, so images_of_text must be 0.
- SC 1.4.10 Reflow: Content must reflow at 320 CSS pixels wide without two-dimensional scrolling, so reflow_failures must be 0.
- SC 1.4.11 Non-text contrast: UI components and meaningful graphics must have at least 3:1 contrast, so non_text_contrast_failures must be 0.
- SC 1.4.12 Text spacing: No content may be lost when users increase line, paragraph, letter and word spacing, so text_spacing_failures must be 0.
- SC 1.4.13 Content on hover or focus: Content shown on hover or focus must be dismissible, hoverable and persistent, so hover_content_failures must be 0.
- SC 2.4.5 Multiple ways: There must be more than one way to find a page within the site, so missing_multiple_ways must be 0.
- SC 2.4.6 Headings and labels: Headings must describe their topic and must not be empty, so empty_headings must be 0.
- SC 2.4.6 Headings and labels: Headings and labels must describe their topic or purpose, so headings_labels_not_descriptive must be 0.
- SC 2.4.7 Focus visible: Keyboard focus must always be visible, so focus_not_visible must be 0.
- SC 2.4.11 Focus not obscured (minimum): A focused component must not be entirely hidden by author content, so focus_obscured must be 0.
- SC 2.5.7 Dragging movements: Dragging actions must have a single-pointer alternative, so drag_without_single_pointer_alternative must be 0.
- SC 2.5.8 Target size (minimum): Pointer targets must be at least 24 by 24 CSS pixels or adequately spaced, so targets_below_24px must be 0.
- SC 3.1.2 Language of parts: Passages in another language must declare that language, so language_of_parts_missing must be 0.
- SC 3.2.3 Consistent navigation: Navigation repeated across pages must keep the same relative order, so inconsistent_navigation must be 0.
- SC 3.2.4 Consistent identification: Components with the same function must be identified consistently, so inconsistent_identification must be 0.
- SC 3.3.3 Error suggestion: When an input error is detected and a correction is known, it must be suggested, so errors_without_suggestion must be 0.
- SC 3.3.4 Error prevention (legal, financial, data): Legal, financial or data-changing submissions must be reversible, checked or confirmable, so no_error_prevention_on_commitments must be 0.
- SC 3.3.8 Accessible authentication (minimum): Login must not require a cognitive function test without an alternative, so auth_cognitive_test_without_alternative must be 0.
- SC 4.1.3 Status messages: Status messages must be announced by assistive technology without moving focus, so status_messages_not_announced must be 0.

## Level AAA

- SC 1.2.6 Sign language (prerecorded): Every prerecorded video with audio must have sign language interpretation, so prerecorded_video_without_sign_language must be 0.
- SC 1.2.7 Extended audio description (prerecorded): Where pauses are too short for audio description, extended audio description must be provided, so extended_audio_description_missing must be 0.
- SC 1.2.8 Media alternative (prerecorded): Every prerecorded video must have a full text media alternative, so prerecorded_video_without_media_alternative must be 0.
- SC 1.2.9 Audio-only (live): Every live audio-only stream must have a real-time text alternative, so live_audio_without_alternative must be 0.
- SC 1.3.6 Identify purpose: The purpose of UI components, icons and regions must be programmatically determinable, so purpose_not_identified must be 0.
- SC 1.4.6 Contrast (enhanced): Text must have a contrast ratio of at least 7:1 (4.5:1 for large text), so enhanced_contrast_failures must be 0.
- SC 1.4.7 Low or no background audio: Background sound under prerecorded speech must be at least 20 dB quieter or switchable off, so background_audio_too_loud must be 0.
- SC 1.4.8 Visual presentation: Blocks of text must allow user colors, width up to 80 characters, no justification, 1.5 line spacing and 200 percent resize, so visual_presentation_failures must be 0.
- SC 1.4.9 Images of text (no exception): Images of text may be used only for decoration or where essential, so images_of_text_any must be 0.
- SC 2.1.3 Keyboard (no exception): All functionality must be keyboard operable with no exceptions, so keyboard_no_exception_failures must be 0.
- SC 2.2.3 No timing: Timing must not be an essential part of any activity except live events, so time_limits_present must be 0.
- SC 2.2.4 Interruptions: Interruptions must be postponable or suppressible except emergencies, so interruptions_not_postponable must be 0.
- SC 2.2.5 Re-authenticating: After a session expires, users must be able to continue without losing data, so data_lost_on_reauthentication must be 0.
- SC 2.2.6 Timeouts: Users must be warned of inactivity timeouts that cause data loss, so timeout_data_loss_not_warned must be 0.
- SC 2.3.2 Three flashes: Nothing may flash more than three times per second, so any_flashing_content must be 0.
- SC 2.3.3 Animation from interactions: Motion animation triggered by interaction must be possible to disable, so motion_animation_not_disableable must be 0.
- SC 2.4.8 Location: Users must be told where they are within a set of pages, so location_not_indicated must be 0.
- SC 2.4.9 Link purpose (link only): Each link's purpose must be clear from its text alone, so links_ambiguous_out_of_context must be 0.
- SC 2.4.10 Section headings: Content sections must be organized with headings, so sections_without_headings must be 0.
- SC 2.4.12 Focus not obscured (enhanced): No part of a focused component may be hidden by author content, so focus_partially_obscured must be 0.
- SC 2.4.13 Focus appearance: Focus indicators must be at least as large as a 2 CSS pixel perimeter with 3:1 change in contrast, so focus_indicator_too_weak must be 0.
- SC 2.5.5 Target size (enhanced): Pointer targets must be at least 44 by 44 CSS pixels, so targets_below_44px must be 0.
- SC 2.5.6 Concurrent input mechanisms: Content must not restrict use of the input methods available on a platform, so input_modality_restricted must be 0.
- SC 3.1.3 Unusual words: Jargon and idioms must have a way to find their definitions, so unusual_words_undefined must be 0.
- SC 3.1.4 Abbreviations: Abbreviations must have a way to find their expanded form, so abbreviations_unexpanded must be 0.
- SC 3.1.5 Reading level: Text above lower secondary reading level must have a simpler version or supplement, so reading_level_too_high must be 0.
- SC 3.1.6 Pronunciation: Words whose meaning depends on pronunciation must have a way to find it, so ambiguous_pronunciation must be 0.
- SC 3.2.5 Change on request: Context changes must happen only on user request or be possible to turn off, so unrequested_context_change must be 0.
- SC 3.3.5 Help: Context-sensitive help must be available, so context_help_missing must be 0.
- SC 3.3.6 Error prevention (all): Every submission must be reversible, checked or confirmable, so no_error_prevention_all_submissions must be 0.
- SC 3.3.9 Accessible authentication (enhanced): Login must not require any cognitive function test, including object or image recognition, so auth_cognitive_test_any must be 0.

## Conformance

- Any audited success criterion that fails makes the page non-conformant at the target level.
- A page is conformant at the target level only when the audit is complete and no audited success criterion fails.
