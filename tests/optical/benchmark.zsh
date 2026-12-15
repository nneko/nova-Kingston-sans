set -eu
/usr/bin/python3 -B aux/analyze.py Regular=builds/NovaKingstonSans-Regular.otf SemiBold=builds/NovaKingstonSans-SemiBold.otf Bold=builds/NovaKingstonSans-Bold.otf Italic=builds/NovaKingstonSans-Italic.otf Monospace=builds/NovaKingstonSans-Monospace.otf
for s in Regular Nova SemiBold Bold Italic Monospace Chiron NotoCJK Ubuntu;do
 case $s in
 SemiBold) refs='ChironSemiBold NotoCJKBold UbuntuBold Noto';;
 Bold) refs='ChironBold NotoCJKBold UbuntuBold Noto';;
 Italic) refs='Chiron Noto NotoCJK UbuntuItalic';;
 Monospace) refs='Chiron Noto NotoCJK UbuntuMono';;
 Chiron) refs='Noto NotoCJK Ubuntu';;
 NotoCJK) refs='Chiron Ubuntu';;
 Ubuntu) refs='Chiron Noto NotoCJK';;
 *) refs='Chiron Noto NotoCJK Ubuntu';;
 esac
 /usr/bin/python3 -B aux/compare.py "$s" ${=refs} NotoMath NotoSymbols
done > validation/statistics.txt
for s in Nova Regular Chiron;do /usr/bin/python3 -B aux/independent.py "$s" Noto NotoCJK Ubuntu NotoMath NotoSymbols;done > validation/independent/summary.txt
