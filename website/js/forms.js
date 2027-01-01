/* Wax Smash Burgers: quote and contact forms. Both post to /api/contact, which emails WAX.
   If sending fails, the visitor is asked to try again or call. */
/* Show a US number as (805) 905-5010; leave anything else as typed. */
function waxPhone(s){var d=String(s||'').replace(/\D/g,'').replace(/^1(?=\d{10}$)/,'');return d.length===10?'('+d.slice(0,3)+') '+d.slice(3,6)+'-'+d.slice(6):String(s||'').trim()}
(function(){
function newId(){return Date.now().toString(36)+Math.random().toString(36).slice(2,10)}
function track(name){(window.dataLayer=window.dataLayer||[]).push({event:name})}
/* GA4 event after a form is accepted: form type and how they heard about us. Never name, email, phone or message. */
window.waxLead=function(type,heard){(window.dataLayer=window.dataLayer||[]).push({event:'form_success',form_type:type,lead_source:heard||'not given'})};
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
    var next=['event','date','guests','start','end','city'].filter(function(n){return !form.elements[n].value})[0]||'name';
    box.scrollIntoView();form.elements[next].focus({preventScroll:true});
  });
  var msgs={event:'Pick the kind of event.',date:'Pick a date from today on.',guests:'Enter a guest count of 1 or more.',start:'Pick a start time.',end:'Pick an end time that differs from the start.',city:'Enter the city.',name:'Enter your name.',phone:'Enter a 10-digit phone number.',email:'Enter an email like name@example.com.',heard:'Tell us how you heard about us.',notes:'Tell us a little about your event.'};
  function bad(n){
    var f=form.elements[n],v=f.value.trim();
    if(n==='phone')return v.replace(/\D/g,'').replace(/^1(?=\d{10}$)/,'').length!==10;
    if(n==='email')return !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v);
    if(n==='end'&&v&&v===form.elements.start.value)return true;
    return !v||!f.checkValidity();
  }
  function mark(n){
    var b=bad(n),f=form.elements[n];
    f.setAttribute('aria-invalid',b);document.getElementById(f.getAttribute('aria-describedby').split(' ')[0]).textContent=b?msgs[n]:'';return b;
  }
  Object.keys(msgs).forEach(function(n){form.elements[n].addEventListener('input',function(){if(this.getAttribute('aria-invalid')==='true')mark(n)})});
  var button=el(form,'button[type=submit]'),label=button.textContent,id=newId();
  /* Under the guest count: a note when the group is below the minimum for that time (100 during booth hours, 50 otherwise). It does not block sending. */
  var RULES=window.WAX_CATERING,note=el(form,'#f-guests-note');
  function under(){return !!RULES&&RULES.underMinimum(form.elements.guests.value,form.elements.date.value,form.elements.start.value,form.elements.end.value)}
  function checkMin(){if(!note)return;var u=under();note.hidden=!u;if(u)note.textContent=RULES.duringBooth(form.elements.date.value,form.elements.start.value,form.elements.end.value)?'During booth hours, WAX Smash Burgers catering needs at least '+RULES.minGuests+' guests. On Sunday, Monday or before 5 PM, the minimum is '+RULES.minGuestsOther+' guests.':'WAX Smash Burgers catering needs at least '+RULES.minGuestsOther+' guests.'}
  ['guests','date','start','end'].forEach(function(n){form.elements[n].addEventListener('input',checkMin);form.elements[n].addEventListener('change',checkMin)});
  checkMin();
  function v(n){return form.elements[n].value.trim()}
  var when='';
  function show(saved,phone,email){
    var first=v('name').split(/\s+/)[0];
    el(done,'h3').textContent=saved?'Thanks, '+first+'!':'Sorry, that didn\'t go through';
    el(done,'[data-body]').textContent=saved?'We received your catering request for '+when+'. We\'ll reach out at '+phone+' or '+email+' to confirm your request, ask any additional questions, or provide an invoice for payment.':'Your request wasn\'t sent. Please try again, or call us at (909) 349-5175.';
    el(done,'[data-edit]').hidden=saved;
    form.hidden=true;done.hidden=false;el(done,'h3').focus();
  }
  form.addEventListener('focusin',function(){track('quote_start')},{once:true});
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var wrong=Object.keys(msgs).filter(mark);
    if(wrong.length){form.elements[wrong[0]].focus();return}
    var p=v('date').split('-');when=(+p[1])+'/'+(+p[2])+'/'+p[0];
    var url='/api/contact/';
    var data={form:'quote',id:id,page:location.pathname,source:SRC.source,campaign:SRC.campaign,website:v('website')};
    Object.keys(msgs).forEach(function(n){data[n]=v(n)});
    var stop=new AbortController(),timer=setTimeout(function(){stop.abort()},15000);
    button.disabled=true;button.textContent='Sending...';
    fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:stop.signal}).then(function(r){return r.json()}).then(function(r){
      if(!r.ok)throw new Error(r.error||'not saved');
      track('quote_saved');waxLead('catering',v('heard'));show(true,waxPhone(v('phone')),v('email'));
    }).catch(function(){track('quote_failed');show(false)}).then(function(){clearTimeout(timer);button.disabled=false;button.textContent=label});
  });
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

/* Contact form. Emails WAX through /api/contact. */
(function(){
window.WaxContact=function(root){
  var box=(root||document).querySelector('[data-contact]');if(!box)return;
  var form=box.querySelector('form'),done=box.querySelector('.done'),button=form.querySelector('button[type=submit]'),label=button.textContent;
  var id=Date.now().toString(36)+Math.random().toString(36).slice(2,10);
  var msgs={name:'Enter your name.',email:'Enter an email like name@example.com.',topic:'Pick a topic.',heard:'Tell us how you heard about us.',message:'Write a short message.'};
  function track(n){(window.dataLayer=window.dataLayer||[]).push({event:n})}
  function v(n){return form.elements[n].value.trim()}
  function mark(n){
    var f=form.elements[n],bad=!v(n)||!f.checkValidity()||(n==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v(n)));
    f.setAttribute('aria-invalid',bad);document.getElementById(f.getAttribute('aria-describedby')).textContent=bad?msgs[n]:'';return bad;
  }
  Object.keys(msgs).forEach(function(n){form.elements[n].addEventListener('input',function(){if(this.getAttribute('aria-invalid')==='true')mark(n)})});
  function show(saved){
    done.querySelector('h3').textContent=saved?'Thanks, '+v('name').split(/\s+/)[0]+'!':'Sorry, that didn\'t go through';
    done.querySelector('[data-body]').textContent=saved?'We will respond to '+(v('phone')?waxPhone(v('phone'))+' or ':'')+v('email')+' within 24 hours.':'Your message wasn\'t sent. Please try again, or call us at (909) 349-5175.';
    done.querySelector('[data-edit]').hidden=saved;
    form.hidden=true;done.hidden=false;done.querySelector('h3').focus();
  }
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var wrong=Object.keys(msgs).filter(mark);if(wrong.length){form.elements[wrong[0]].focus();return}
    var url='/api/contact/';
    var src={};try{src=JSON.parse(sessionStorage.getItem('wax-src'))||{}}catch(x){}
    var data={form:'contact',id:id,page:location.pathname,source:src.source,campaign:src.campaign};
    ['name','email','phone','topic','heard','message','website'].forEach(function(n){data[n]=v(n)});
    var stop=new AbortController(),timer=setTimeout(function(){stop.abort()},15000);
    button.disabled=true;button.textContent='Sending...';
    fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:stop.signal}).then(function(x){return x.json()}).then(function(x){
      if(!x.ok)throw new Error(x.error||'not saved');track('contact_sent');window.waxLead&&waxLead('contact',v('heard'));show(true);
    }).catch(function(){track('contact_failed');show(false)}).then(function(){clearTimeout(timer);button.disabled=false;button.textContent=label});
  });
  done.querySelector('[data-edit]').addEventListener('click',function(){done.hidden=true;form.hidden=false;form.elements.name.focus()});
  var bar=document.querySelector('.bar');
  if(bar&&window.IntersectionObserver)new IntersectionObserver(function(en){bar.toggleAttribute('data-off',en[en.length-1].isIntersecting)}).observe(box);
};
})();
WaxContact(document);
