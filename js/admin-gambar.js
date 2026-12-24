/* Sisipkan foto ke isi tulisan (panel admin). Foto diperkecil di browser (maks lebar 1600px, WebP 80); file asli tidak diunggah.
   Pakai: GWM_Gambar.pasang({client: supabaseClient, textarea: elemenIsi, isHtml: function(){return true|false}}) */
(function(){
  var BUCKET="blog-images", MAKS=1600, MUTU=0.8;
  function ukuran(w,h){ if(w<=MAKS) return [w,h]; return [MAKS, Math.max(1,Math.round(h*MAKS/w))]; }
  function esc(t){return String(t).replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
  function kode(url,alt,cap,w,h,isHtml){
    alt=alt.replace(/\s+/g," ").trim(); cap=(cap||"").replace(/\s+/g," ").trim();
    if(!isHtml) return "![" + alt.replace(/[\[\]]/g,"") + "](" + url + ")" + (cap?" "+cap:"");
    return '<figure><img src="'+url+'" alt="'+esc(alt)+'" width="'+w+'" height="'+h+'" loading="lazy" decoding="async">'+(cap?"<figcaption>"+esc(cap)+"</figcaption>":"")+"</figure>";
  }
  async function kompres(file){
    if(!/^image\//.test(file.type)) throw new Error("Pilih file gambar.");
    var bmp=await createImageBitmap(file,{imageOrientation:"from-image"}), s=ukuran(bmp.width,bmp.height);
    var c=document.createElement("canvas"); c.width=s[0]; c.height=s[1];
    var g=c.getContext("2d"); g.imageSmoothingQuality="high"; g.drawImage(bmp,0,0,s[0],s[1]); bmp.close();
    var blob=await new Promise(function(r){c.toBlob(r,"image/webp",MUTU)});
    if(!blob||blob.type!=="image/webp") throw new Error("Browser ini tidak bisa membuat WebP. Pakai Chrome.");
    return {blob:blob,w:s[0],h:s[1]};
  }
  async function unggah(client,file){
    var k=await kompres(file), d=new Date();
    var path=d.getFullYear()+"/"+("0"+(d.getMonth()+1)).slice(-2)+"/"+d.getTime().toString(36)+Math.random().toString(36).slice(2,6)+"-"+k.w+"x"+k.h+".webp";
    /* nama selalu baru, jadi aman di-cache 1 tahun oleh CDN dan browser */
    var r=await client.storage.from(BUCKET).upload(path,k.blob,{contentType:"image/webp",cacheControl:"31536000",upsert:false});
    if(r.error) throw r.error;
    return {url:client.storage.from(BUCKET).getPublicUrl(path).data.publicUrl,w:k.w,h:k.h,size:k.blob.size};
  }
  function sisip(ta,teks){
    var a=ta.selectionStart,b=ta.selectionEnd,v=ta.value;
    ta.value=v.slice(0,a)+"\n\n"+teks+"\n\n"+v.slice(b);
    ta.dispatchEvent(new Event("input",{bubbles:true}));
  }
  function pasang(o){
    var ta=o.textarea, box=document.createElement("fieldset");
    box.innerHTML='<legend>Sisipkan foto</legend><input type="file" accept="image/*"> <input type="text" placeholder="Alt text (wajib): apa isi fotonya" maxlength="150"> <input type="text" placeholder="Caption / sumber foto (opsional)" maxlength="200"> <button type="button">Unggah &amp; sisipkan</button> <span role="status"></span>';
    ta.parentNode.insertBefore(box,ta);
    var i=box.querySelectorAll("input"), btn=box.querySelector("button"), st=box.querySelector("span");
    btn.onclick=async function(){
      var f=i[0].files[0], alt=i[1].value.trim();
      if(!f){st.textContent="Pilih foto dulu.";return}
      if(!alt){st.textContent="Alt text wajib diisi.";i[1].focus();return}
      btn.disabled=true; st.textContent="Mengompres dan mengunggah…";
      try{
        var u=await unggah(o.client,f);
        sisip(ta,kode(u.url,alt,i[2].value,u.w,u.h,!!(o.isHtml&&o.isHtml())));
        st.textContent="Masuk: "+u.w+"×"+u.h+", "+Math.round(u.size/1024)+" KB"; i[0].value=i[1].value=i[2].value="";
      }catch(e){st.textContent="Gagal: "+(e&&e.message||e)}
      btn.disabled=false;
    };
  }
  window.GWM_Gambar={pasang:pasang,unggah:unggah,kompres:kompres,kode:kode};
})();
