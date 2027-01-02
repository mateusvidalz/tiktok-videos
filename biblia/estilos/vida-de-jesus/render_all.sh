cd /root/films/vida-de-jesus
n=0
for pair in "realismo:1 Realismo cinematografico" "aguada-nanquim:3 Aguada de nanquim" "comercial-premium:4 Comercial premium" "colagem-papel:5 Colagem de papel"; do
  st=${pair%%:*}; name=${pair#*:}
  timeout 1500 python3 tools/make.py final --film film-$st.html --workers 2 > logs/make-$st.txt 2>&1
  v=$(ls -t renders/film-v*.mp4 | head -1)
  cp "$v" "entrega/Vida de Jesus - $name.mp4"; echo "$st <- $v" >> logs/render_all.txt
done
echo DONE >> logs/render_all.txt
