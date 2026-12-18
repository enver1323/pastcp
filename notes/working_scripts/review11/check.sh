#!/bin/sh
/home/claude/work/review11/build.sh | grep -v "^notes\|notes.pdf" 
B=$(cat /home/claude/work/review11/builddir.txt)
N=$(pdfinfo $B/main.pdf | awk '/Pages/{print $2}')
echo "pages $N | notes $(pdfinfo $B/notes.pdf | awk '/Pages/{print $2}')"
for p in 8 9 10 11 12; do pdftotext -f $p -l $p -layout $B/main.pdf - | grep -n "5.2. Limitations\|Impact Statement\|      References\|A map of the appendix" | sed "s/^/p$p: /" | cut -c1-40; done
echo "fig4/5 on p7: $(pdftotext -f 7 -l 7 -layout $B/main.pdf - | grep -c 'Figure 4\.\|Figure 5\.')"
