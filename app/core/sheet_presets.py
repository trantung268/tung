"""Built-in labels for the four reference sheets. Order matters."""
PRESETS = {
    'uppercase': ('Chữ HOA', ['ABCDEF', 'GHIJKL', 'MNOPQR', 'STUVWX', 'YZ']),
    'lowercase': ('chữ thường', ['abcdef', 'ghijkl', 'mnopqr', 'stuvwx', 'yz']),
    # Follows the supplied reference image, not the differently arranged list in the brief.
    'symbols': ('Số và ký hiệu', ['012345', '6789', '.,:;!?', "'\"`~", '@#$%^&', '-()[]{}', '*_+=', '\\|/<>€£¥₫', '…•°©®™']),
    'vietnamese': ('Chữ và dấu tiếng Việt', ['ĂÂĐÊÔƠƯ', 'ăâđêôơư', ['\u0301','\u0300','\u0309','\u0303','\u0323','\u0302','\u0306','\u031b','\ue000']]),
}
