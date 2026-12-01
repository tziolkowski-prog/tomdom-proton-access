const $=id=>document.getElementById(id);
let tokenClient=null,accessToken=null,expiresAt=0;
const SCOPES="https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/gmail.send";
function status(msg,error=false){$("status").textContent=msg;$("status").style.color=error?"#a32626":"#24643c";}
function connected(on){$("refresh").disabled=!on;$("send").disabled=!on;$("disconnect").hidden=!on;}
function b64url(bytes){let s="";for(let i=0;i<bytes.length;i++)s+=String.fromCharCode(bytes[i]);return btoa(s).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");}
function utf8b64url(str){return b64url(new TextEncoder().encode(str));}
async function api(path,options={}){if(!accessToken||Date.now()>expiresAt){accessToken=null;connected(false);throw new Error("Sesja wygasła. Połącz ponownie konto Google.");}const r=await fetch("https://gmail.googleapis.com/gmail/v1/users/me/"+path,{...options,headers:{Authorization:"Bearer "+accessToken,"Content-Type":"application/json",...(options.headers||{})}});if(!r.ok){const e=await r.json().catch(()=>({}));throw new Error(e.error?.message||"Błąd Gmail API: "+r.status);}return r.status===204?{}:r.json();}
function header(headers,name){return headers?.find(h=>h.name.toLowerCase()===name.toLowerCase())?.value||"";}
async function loadMessages(){status("Pobieram wiadomości...");$("messages").innerHTML="";try{const list=await api("messages?maxResults=20&labelIds=INBOX");if(!list.messages?.length){$("messages").textContent="Skrzynka odbiorcza jest pusta.";status("Pobrano skrzynkę.");return;}const details=await Promise.all(list.messages.slice(0,20).map(m=>api("messages/"+m.id+"?format=metadata&metadataHeaders=From&metadataHeaders=Subject&metadataHeaders=Date")));for(const m of details){const item=document.createElement("article");item.style.cssText="padding:12px 0;border-bottom:1px solid #e5e9f0";const from=document.createElement("strong");from.textContent=header(m.payload?.headers,"From")||"(nieznany nadawca)";const subject=document.createElement("div");subject.textContent=header(m.payload?.headers,"Subject")||"(bez tematu)";const date=document.createElement("small");date.textContent=header(m.payload?.headers,"Date");const snippet=document.createElement("p");snippet.className="small";snippet.textContent=m.snippet||"";item.append(from,subject,date,snippet);$("messages").append(item);}status("Pobrano "+details.length+" wiadomości.");}catch(e){status(e.message,true);}}
async function connect(){
  const clientId=$("clientId").value.trim();
  if(!clientId.endsWith(".apps.googleusercontent.com")){status("Wpisz prawidłowy identyfikator klienta OAuth Google.",true);return;}
  if(!window.google?.accounts?.oauth2){status("Moduł logowania Google jeszcze się ładuje. Spróbuj za chwilę.",true);return;}
  $("connect").disabled=true;
  status("Otwieram bezpieczne logowanie Google...");
  const finish=()=>{$("connect").disabled=false;};
  tokenClient=google.accounts.oauth2.initTokenClient({
    client_id:clientId,
    scope:SCOPES,
    callback:async response=>{
      finish();
      if(response.error||!response.access_token){
        status("Google nie przekazał tokenu: "+(response.error||"brak access_token")+". Spróbuj ponownie.",true);
        return;
      }
      accessToken=response.access_token;
      expiresAt=Date.now()+(Number(response.expires_in||3600)-60)*1000;
      connected(true);
      status("Token odebrany. Sprawdzam dostęp do Gmail...");
      try{
        const profile=await api("profile");
        $("account").textContent="Połączono: "+(profile.emailAddress||"konto Google");
        status("Połączono z Gmail. Pobieram skrzynkę...");
        await loadMessages();
      }catch(e){
        accessToken=null;expiresAt=0;connected(false);
        status("Token otrzymano, ale Gmail API zwróciło błąd: "+e.message,true);
      }
    },
    error_callback:error=>{
      finish();
      status("Okno logowania Google: "+(error?.type||"nie udało się otworzyć lub zostało zamknięte")+". Kliknij Połącz z Gmail i zezwól na wyskakujące okno.",true);
    }
  });
  try{
    // Google ma już zapisaną zgodę, więc nie wymuszamy ponownego ekranu consent.
    tokenClient.requestAccessToken({prompt:"select_account"});
  }catch(e){
    finish();
    status("Nie udało się uruchomić logowania Google: "+e.message,true);
  }
}
$("connect").addEventListener("click",connect);
$("disconnect").addEventListener("click",()=>{if(accessToken&&window.google?.accounts?.oauth2)google.accounts.oauth2.revoke(accessToken);accessToken=null;expiresAt=0;$("account").textContent="";$("messages").textContent="Rozłączono konto.";connected(false);status("Konto zostało rozłączone.");});
$("refresh").addEventListener("click",loadMessages);
$("send").addEventListener("click",async()=>{const to=$("to").value.trim(),subject=$("subject").value.trim(),body=$("body").value;if(!to||!subject||!body.trim()){status("Uzupełnij odbiorcę, temat i treść.",true);return;}if(!$("confirmSend").checked){status("Zaznacz potwierdzenie przed wysłaniem.",true);return;}if(!confirm("Wysłać tę wiadomość z Gmaila do: "+to+"?"))return;const raw=["To: "+to,"Subject: =?UTF-8?B?"+btoa(unescape(encodeURIComponent(subject)))+"?=","MIME-Version: 1.0","Content-Type: text/plain; charset=UTF-8","Content-Transfer-Encoding: base64","",""+btoa(unescape(encodeURIComponent(body)))].join("\r\n");try{await api("messages/send",{method:"POST",body:JSON.stringify({raw:utf8b64url(raw)})});status("Wiadomość została wysłana przez Gmail.");$("confirmSend").checked=false;$("to").value="";$("subject").value="";$("body").value="";}catch(e){status("Nie wysłano: "+e.message,true);}});
if("serviceWorker"in navigator)window.addEventListener("load",()=>navigator.serviceWorker.register("./sw.js").catch(()=>{}));
