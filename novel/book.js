/* ===== 书籍详情页脚本 =====
   书籍 ID 由页面提供：<body bookid="jingshan">  */

const BOOK_ID = document.body.getAttribute('bookid') || '';
const READ_KEY = 'novelRead-' + BOOK_ID;
function getLastChapter(){
  try { return parseInt(localStorage.getItem(READ_KEY), 10) || 0; }
  catch(e){ return 0; }
}
function setLastChapter(n){
  try { localStorage.setItem(READ_KEY, String(n)); } catch(e){}
}
function chapterUrl(n){
  return 'read/ch-' + n + '.html';
}
function chapterNo(link){
  var m = (link.getAttribute('href') || '').match(/ch-(\d+)\.html/);
  return m ? parseInt(m[1], 10) : 0;
}
function chapterExists(n){
  return !!document.querySelector('[bookdir] .atcl[href="' + chapterUrl(n) + '"]');
}
var startBtn = document.getElementById('startRead');
if(startBtn){
  startBtn.addEventListener('click', function(){
    var n = getLastChapter();
    if(!n || !chapterExists(n)) n = 1;
    setLastChapter(n);
    location.href = chapterUrl(n);
  });
}
document.querySelectorAll('[bookdir] .atcl').forEach(function(link){
  link.addEventListener('click', function(){
    var n = chapterNo(link);
    if(n) setLastChapter(n);
  });
});
function renderProgress(){
  var el = document.getElementById('readProgress');
  if(!el) return;
  var total = parseInt(el.getAttribute('data-total'), 10) || 0;
  var n = getLastChapter();
  if(!n || !chapterExists(n)) n = 0;
  el.textContent = n ? ('读到第' + n + '章，共' + total + '章') : ('共' + total + '章');
}
renderProgress();