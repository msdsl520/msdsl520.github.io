/* ===== 章节正文页共用脚本 =====
   <body bookid="jingshan" chapter="7" hasnext="true">  */
const BOOK_ID = document.body.getAttribute('bookid') || '';
const READ_KEY = 'novelRead-' + BOOK_ID;
const CHAPTER_NO = parseInt(document.body.getAttribute('chapter'), 10) || 1;
const HAS_NEXT = document.body.getAttribute('hasnext') === 'true';
try { localStorage.setItem(READ_KEY, String(CHAPTER_NO)); } catch(e) {}
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
if(prevBtn) prevBtn.disabled = CHAPTER_NO <= 1;
if(nextBtn) nextBtn.disabled = !HAS_NEXT;
if(prevBtn) prevBtn.addEventListener('click', function(){
  location.href = 'ch-' + (CHAPTER_NO - 1) + '.html';
});
if(nextBtn) nextBtn.addEventListener('click', function(){
  location.href = 'ch-' + (CHAPTER_NO + 1) + '.html';
});
