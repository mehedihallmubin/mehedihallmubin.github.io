/* 13. community.js - Community section for the personal website.
   Join links per community, saved in Admin (localStorage, per device).
   A community with no saved invite link is hidden, and the whole
   Communities section hides when none has a real link.
   No invite link is ever invented. */
(function(){
  var KEY='pw_community_links';
  var mem={};
  // Save the links object (localStorage first, memory fallback).
  function store(v){ try{ localStorage.setItem(KEY,v); }catch(e){ mem[KEY]=v; } }
  // Read the links object (localStorage first, memory fallback).
  function read(){ try{ return localStorage.getItem(KEY); }catch(e){ return mem[KEY]||null; } }
  // Shortcut for document.getElementById.
  function $(id){ return document.getElementById(id); }
  // Load the saved invite links (empty object when none are saved).
  function getLinks(){ try{ return JSON.parse(read()||'{}'); }catch(e){ return {}; } }
  // Platform homepages used while no real invite link is saved.
  // (Admin form labels only; the public site never links to them.)
  var DEFAULTS={ discord:'https://discord.com', whatsapp:'https://www.whatsapp.com', telegram:'https://telegram.org', facebook:'https://www.facebook.com', youtube:'https://www.youtube.com', reddit:'https://www.reddit.com', instagram:'https://www.instagram.com', x:'https://x.com', linkedin:'https://www.linkedin.com' };
  // Apply the saved links to the Join buttons (the cards live on Home only).
  // A community with no saved invite link is hidden; the whole section
  // hides when none has a real link. The heading count follows the
  // visible (connected) communities.
  function render(){
    var links=getLinks();
    var visible=0;
    Array.prototype.slice.call(document.querySelectorAll('[data-community]')).forEach(function(el){
      var key=el.getAttribute('data-community');
      var url=(links[key]||'').trim();
      var a = el.tagName === 'A' ? el : el.querySelector('.community-join');
      if(!a) return;
      if(url){ el.style.display=''; a.setAttribute('href',url); a.classList.add('linked'); visible++; }
      else { el.style.display='none'; a.classList.remove('linked'); }
    });
    var h=$('community-h');
    if(h){
      Array.prototype.slice.call(h.childNodes).forEach(function(n){
        if(n.nodeType===3 && /\(/.test(n.nodeValue)){
          n.nodeValue=n.nodeValue.replace(/\(\d+\)/,'('+visible+')');
        }
      });
    }
    var sec=$('community');
    if(sec) sec.style.display = visible ? '' : 'none';
  }
  // Fill the Admin fields with the saved links.
  function fillAdmin(){
    var links=getLinks();
    Object.keys(DEFAULTS).forEach(function(key){
      var el=$('cl-'+key);
      if(el) el.value=links[key]||'';
    });
    var s=$('community-saved'); if(s) s.hidden=true;
  }
  // Save the Admin fields (a bare domain gets https:// added).
  function saveAdmin(){
    var links={};
    Object.keys(DEFAULTS).forEach(function(key){
      var el=$('cl-'+key);
      var v=el?el.value.trim():'';
      if(v && !/^https?:\/\//i.test(v)) v='https://'+v;
      if(v) links[key]=v;
    });
    store(JSON.stringify(links));
    render();
    var s=$('community-saved'); if(s){ s.hidden=false; setTimeout(function(){ s.hidden=true; }, 3000); }
  }
  var saveBtn=$('community-save');
  if(saveBtn) saveBtn.addEventListener('click', saveAdmin);
  // Fill the Admin fields whenever the panel opens (via the #admin link).
  document.addEventListener('pw-admin-open', fillAdmin);
  var openBtn=$('admin-open');
  if(openBtn) openBtn.addEventListener('click', fillAdmin);
  render();
})();
