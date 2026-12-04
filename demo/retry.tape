# Run from the repository root with: vhs demo/retry.tape
Output demo/retry.gif
Set Shell bash
Set FontSize 19
Set Width 940
Set Height 680
Set Padding 20
Set Theme "Catppuccin Mocha"
Set TypingSpeed 55ms
Set Framerate 24
Set PlaybackSpeed 1.5

Hide
Type "export PS1='$ '; unset NO_COLOR; clear"
Enter
Sleep 250ms
Show
Type "python3 demo/retry_round.py challenge --num 1"
Enter
Wait+Screen /German/
Sleep 450ms
Type "keine Ahnung"
Enter
Wait+Screen /Correct answer: Baum/
Sleep 1400ms
Type "y"
Enter
Wait+Screen /Retry 01\/01/
Sleep 450ms
Type "Baum"
Enter
Wait+Screen /Result: 1 out of 1 correct/
Sleep 250ms
Screenshot demo/retry.png
Sleep 2700ms
