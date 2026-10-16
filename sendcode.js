const mask=document.getElementById('mask');
const openModalBtn=document.getElementById('openModalBtn');
const closeBtn=document.getElementById('closeModal');
const meowInput=document.getElementById('meow');
const smsCodeInput=document.getElementById('smsCode');
const sendBtn=document.getElementById('sendBtn');
const confirmBtn=document.getElementById('confirmBtn');
let vcode=0;
let countDownTimer=null;
const totalSecond=60;
openModalBtn.addEventListener('click',()=>{
  mask.style.display='flex';
})
function closeModal(){
  mask.style.display='none';
  if(countDownTimer){
    clearInterval(countDownTimer);
    countDownTimer=null;
    sendBtn.disabled=false;
    sendBtn.textContent='发送验证码';
  }
  smsCodeInput.value='';
}
closeBtn.addEventListener('click', closeModal);
sendBtn.addEventListener('click', async() => {
  const userId=meowInput.value.trim();
  if(!userId){
    alert('请输入Meow账号');
    return;
  }
  let remain=totalSecond;
  sendBtn.disabled=true;
  sendBtn.textContent=`${remain}秒后重发`;
  countDownTimer=setInterval(()=>{
    remain--;
    if (remain<=0){
      clearInterval(countDownTimer);
      countDownTimer=null;
      sendBtn.disabled=false;
      sendBtn.textContent='发送验证码';
    }else{
      sendBtn.textContent = `${remain}秒后重发`;
    }
  },1000);
      vcode=Math.floor(Math.random()*(999999-100000+1))+100000;
  try{
    const res=await fetch(`https://api.chuckfang.com/${encodeURIComponent(userId)}/验证码/您正在订阅CipherPage发布通知，验证码${vcode}?imgurl=https%3a%2f%2fmsdsl520.github.io%2fcipherpage%2ficon.webp`, {
      method:'GET'
    });
    const data = await res.json();
    if(!res.ok){
      alert('发送失败');
    }
  }catch(err){
    alert('发送失败');
  }
})
confirmBtn.addEventListener('click',()=>{
  const phone=meowInput.value.trim();
  const code=smsCodeInput.value.trim();
  if(!phone||!code){
    return;
  }
  if(code!=vcode){
    alert("验证码错误");
  }
  else{
  let sndurl;
  sndurl=`https://api.chuckfang.com/1314520/NEW-SUBSCRIBE/${encodeURIComponent(phone)}`;
  fetch(sndurl,{method:'GET'})
            .then((response)=>{
                const httpStatus=response.status;
                if(httpStatus===200){
                    alert('订阅成功，正式发布时将通过你填写的Meow账号通知');

                }else{
                    alert('订阅失败，请稍后再试');
                }
            })
            .catch(()=>{
                alert('订阅失败，请稍后再试');
            });
  }
  closeModal();
})
