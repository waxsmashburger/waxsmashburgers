/* Wax Smash Burgers: quote and contact forms. Both post to /api/contact, which emails WAX.
   If that fails or email is not set up, the visitor gets a pre-written text to send instead. */
/* Show a US number as (805) 905-5010; leave anything else as typed. */
function waxPhone(s){var d=String(s||'').replace(/\D/g,'').replace(/^1(?=\d{10}$)/,'');return d.length===10?'('+d.slice(0,3)+') '+d.slice(3,6)+'-'+d.slice(6):String(s||'').trim()}
(function(){
var PHONE='+19093495175';
function newId(){return Date.now().toString(36)+Math.random().toString(36).slice(2,10)}
function track(name){(window.dataLayer=window.dataLayer||[]).push({event:name})}
/* First page of the visit decides where the lead came from. */
var SRC=(function(){
  var q=new URLSearchParams(location.search),ref='';
  try{if(document.referrer&&new URL(document.referrer).host!==location.host)ref=new URL(document.referrer).host}catch(e){}
  var now={source:q.get('utm_source')||ref||'direct',campaign:q.get('utm_campaign')||''};
  try{var old=sessionStorage.getItem('wax-src');if(old)return JSON.parse(old);sessionStorage.setItem('wax-src',JSON.stringify(now))}catch(e){}
  return now;
})();
function el(r,s){return r.querySelector(s)}
function start(root){
  root=root||document;
  var box=el(root,'[data-quote]'),quick=el(root,'[data-quick]'),bar=el(root,'.bar');
  var d=new Date(),iso=new Date(d-d.getTimezoneOffset()*6e4).toISOString().slice(0,10);
  root.querySelectorAll('input[type=date]').forEach(function(i){i.min=iso});
  if(!box)return;
  var form=el(box,'form'),done=el(box,'.done');
  if(quick)quick.addEventListener('submit',function(e){
    e.preventDefault();
    ['event','date','guests'].forEach(function(n){form.elements[n].value=quick.elements[n].value});
    var next=['event','date','guests','city'].filter(function(n){return !form.elements[n].value})[0]||'name';
    box.scrollIntoView();form.elements[next].focus({preventScroll:true});
  });
  var msgs={event:'Pick the kind of event.',date:'Pick a date from today on.',guests:'Enter a guest count of 1 or more.',city:'Enter the city.',name:'Enter your name.',phone:'Enter a 10-digit phone number.',email:'Enter an email like name@example.com.',notes:'Tell us a little about your event.'};
  function bad(n){
    var f=form.elements[n],v=f.value.trim();
    if(n==='phone')return v.replace(/\D/g,'').replace(/^1(?=\d{10}$)/,'').length!==10;
    if(n==='email')return !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v);
    return !v||!f.checkValidity();
  }
  function mark(n){
    var b=bad(n),f=form.elements[n];
    f.setAttribute('aria-invalid',b);document.getElementById(f.getAttribute('aria-describedby')).textContent=b?msgs[n]:'';return b;
  }
  Object.keys(msgs).forEach(function(n){form.elements[n].addEventListener('input',function(){if(this.getAttribute('aria-invalid')==='true')mark(n)})});
  var button=el(form,'button[type=submit]'),label=button.textContent,id=newId();
  function v(n){return form.elements[n].value.trim()}
  var when='';
  function show(saved,text,phone,email){
    var first=v('name').split(/\s+/)[0];
    el(done,'h3').textContent=saved?'Thanks, '+first+'!':'One more tap';
    el(done,'[data-body]').textContent=saved?'We received your catering request for '+when+'. We\'ll reach out at '+phone+' or '+email+' to confirm your request, ask any additional questions, or provide an invoice for payment.':'Text this to WAX at (909) 349-5175 to finish. Your quote comes back in the same thread.';
    el(done,'.msg').textContent=text;el(done,'.msg').hidden=saved;
    var sms=el(done,'[data-sms]');sms.href='sms:'+PHONE+'?&body='+encodeURIComponent(text);sms.hidden=saved;
    el(done,'[data-edit]').hidden=saved;
    form.hidden=true;done.hidden=false;el(done,'h3').focus();
  }
  form.addEventListener('focusin',function(){track('quote_start')},{once:true});
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var wrong=Object.keys(msgs).filter(mark);
    if(wrong.length){form.elements[wrong[0]].focus();return}
    var p=v('date').split('-');when=(+p[1])+'/'+(+p[2])+'/'+p[0];
    var text='Catering request for WAX\nEvent: '+v('event')+'\nDate: '+(+p[1])+'/'+(+p[2])+'/'+p[0]+'\nGuests: '+v('guests')+'\nCity: '+v('city')+'\nName: '+v('name')+'\nPhone: '+waxPhone(v('phone'))+'\nEmail: '+v('email')+'\nEvent details: '+v('notes');
    var url='/api/contact/';
    var data={form:'quote',id:id,page:location.pathname,source:SRC.source,campaign:SRC.campaign,website:v('website')};
    Object.keys(msgs).forEach(function(n){data[n]=v(n)});
    var stop=new AbortController(),timer=setTimeout(function(){stop.abort()},15000);
    button.disabled=true;button.textContent='Sending...';
    fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:stop.signal}).then(function(r){return r.json()}).then(function(r){
      if(!r.ok)throw new Error(r.error||'not saved');
      track('quote_saved');show(true,text,waxPhone(v('phone')),v('email'));
    }).catch(function(){track('quote_text_offered');show(false,text)}).then(function(){clearTimeout(timer);button.disabled=false;button.textContent=label});
  });
  el(done,'[data-sms]').addEventListener('click',function(){track('quote_text')});
  el(done,'[data-edit]').addEventListener('click',function(){done.hidden=true;form.hidden=false;form.elements.event.focus()});
  if(bar&&window.IntersectionObserver){
    var seen=new Set(),io=new IntersectionObserver(function(en){
      en.forEach(function(x){x.isIntersecting?seen.add(x.target):seen.delete(x.target)});
      bar.toggleAttribute('data-off',seen.size>0);
    });
    io.observe(box);if(quick)io.observe(quick);
  }
}
document.querySelectorAll('a[href^="tel:"]').forEach(function(a){a.addEventListener('click',function(){track('call')})});
document.querySelectorAll('[data-directions]').forEach(function(a){a.addEventListener('click',function(){track('directions')})});
start(document);
})();

/* Contact form. Emails WAX through /api/contact, otherwise hands off to a text message. */
(function(){
window.WaxContact=function(root){
  var box=(root||document).querySelector('[data-contact]');if(!box)return;
  var form=box.querySelector('form'),done=box.querySelector('.done'),button=form.querySelector('button[type=submit]'),label=button.textContent;
  var id=Date.now().toString(36)+Math.random().toString(36).slice(2,10);
  var msgs={name:'Enter your name.',email:'Enter an email like name@example.com.',topic:'Pick a topic.',message:'Write a short message.'};
  function track(n){(window.dataLayer=window.dataLayer||[]).push({event:n})}
  function v(n){return form.elements[n].value.trim()}
  function mark(n){
    var f=form.elements[n],bad=!v(n)||!f.checkValidity()||(n==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v(n)));
    f.setAttribute('aria-invalid',bad);document.getElementById(f.getAttribute('aria-describedby')).textContent=bad?msgs[n]:'';return bad;
  }
  Object.keys(msgs).forEach(function(n){form.elements[n].addEventListener('input',function(){if(this.getAttribute('aria-invalid')==='true')mark(n)})});
  function show(saved,text){
    done.querySelector('h3').textContent=saved?'Thanks, '+v('name').split(/\s+/)[0]+'!':'One more tap';
    done.querySelector('[data-body]').textContent=saved?'We will respond to '+(v('phone')?waxPhone(v('phone'))+' or ':'')+v('email')+' within 24 hours.':'Text this to WAX at (909) 349-5175 to finish.';
    done.querySelector('.msg').textContent=text;done.querySelector('.msg').hidden=saved;
    var sms=done.querySelector('[data-sms]');sms.href='sms:+19093495175?&body='+encodeURIComponent(text);sms.hidden=saved;
    done.querySelector('[data-edit]').hidden=saved;
    form.hidden=true;done.hidden=false;done.querySelector('h3').focus();
  }
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var wrong=Object.keys(msgs).filter(mark);if(wrong.length){form.elements[wrong[0]].focus();return}
    var text='Message for WAX\nTopic: '+v('topic')+'\n'+v('message')+'\n\n'+v('name')+'\n'+v('email')+(v('phone')?'\n'+waxPhone(v('phone')):'');
    var url='/api/contact/';
    var src={};try{src=JSON.parse(sessionStorage.getItem('wax-src'))||{}}catch(x){}
    var data={form:'contact',id:id,page:location.pathname,source:src.source,campaign:src.campaign};
    ['name','email','phone','topic','message','website'].forEach(function(n){data[n]=v(n)});
    var stop=new AbortController(),timer=setTimeout(function(){stop.abort()},15000);
    button.disabled=true;button.textContent='Sending...';
    fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:stop.signal}).then(function(x){return x.json()}).then(function(x){
      if(!x.ok)throw new Error(x.error||'not saved');track('contact_sent');show(true,text);
    }).catch(function(){show(false,text)}).then(function(){clearTimeout(timer);button.disabled=false;button.textContent=label});
  });
  done.querySelector('[data-edit]').addEventListener('click',function(){done.hidden=true;form.hidden=false;form.elements.name.focus()});
  var bar=document.querySelector('.bar');
  if(bar&&window.IntersectionObserver)new IntersectionObserver(function(en){bar.toggleAttribute('data-off',en[en.length-1].isIntersecting)}).observe(box);
};
})();
WaxContact(document);
