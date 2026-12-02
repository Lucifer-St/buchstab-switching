cd ~/work/ourproof/section-2-3-lean
export PATH=$HOME/.elan/bin:$PATH
ok=0; fail=0; start=$(date +%s)
while read m; do
  if timeout 1800 lake env leanchecker "$m" > /tmp/lc.out 2>&1; then echo "OK $m"; ok=$((ok+1)); else echo "FAIL($?) $m"; cat /tmp/lc.out; fail=$((fail+1)); fi
done < ~/work/audit/modules.txt
echo "SUMMARY ok=$ok fail=$fail seconds=$(( $(date +%s)-start ))"
