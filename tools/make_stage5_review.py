"""UI Pass 2, Phase C, Stage 5: one sheet for each screen of this stage, with the design, and every state before and now.

    python -B tools/make_stage5_review.py --before output/ui-pass2/phase-C/stage5/before --after output/ui-pass2/phase-C/stage5/after

Both folders come from capture_ui_stage5.py. Writes docs/ui_pass2/phase-C/stage5/<screen>.jpg and overview.jpg.
"""
from make_stage1_review import PHASE, main

CONCEPTS = PHASE / 'concepts'
SHEETS = [
    ('controller-lost', 'Controller disconnected and back', CONCEPTS / 'controller_lost.jpg', 'controller-lost', [
        ('controller-lost', 'The controller is gone: the game waits'), ('controller-again', 'It is back')]),
    ('controller-choose', 'Which controller?', CONCEPTS / 'controller_calibrate.jpg', 'controller-choose', [
        ('controller-choose', 'Two controllers'), ('controller-none', 'No controller')]),
    ('controller-calibrate', 'Controller calibration', CONCEPTS / 'controller_calibrate.jpg', 'controller-step-dpad', [
        ('controller-step-first', 'The first step'), ('controller-step-guide', 'A button that not every controller has'), ('controller-step-dpad', 'The directional buttons'),
        ('controller-step-stick', 'A stick'), ('controller-step-last', 'The last step')]),
    ('keyboard', 'On-screen keyboard', CONCEPTS / 'controller_keyboard.jpg', 'keyboard', [
        ('keyboard', 'A name'), ('keyboard-shift', 'With Shift'), ('keyboard-symbols', 'Symbols, for a secret code'), ('keyboard-long', 'A very long text')]),
    ('start', 'Press any button', CONCEPTS / 'press_any_key.jpg', 'start', [('start', 'The picture after the story film')]),
    ('signs', 'Auto-forward and Skipping', PHASE / 'supplied/notification.jpg', 'sign-skip', [
        ('sign-auto', 'The story goes on by itself, Classic style'), ('sign-skip', 'The story is skipped, Ellrijord style')]),
]

if __name__ == '__main__':
    main(SHEETS, PHASE / 'stage5', 'Stage 5', __doc__)
