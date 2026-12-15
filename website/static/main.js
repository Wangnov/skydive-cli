const $ = s => document.querySelector(s);
const en = document.documentElement.lang === 'en';
const menu = $('.menu');
function toggle(open) {
  menu.setAttribute('aria-expanded', String(open));
  $('#nav').classList.toggle('open',open);
  menu.querySelector('img').src=open?'/assets/x.svg':'/assets/list.svg';
}
document.addEventListener('keydown',e=>{if(e.key==='Escape')toggle(false)});
document.addEventListener('click',e=>toggle(menu.contains(e.target) && menu.getAttribute('aria-expanded')==='false'));
let timer;
for(const b of document.querySelectorAll('.copy')) b.onclick=async()=>{
  const code=b.firstElementChild;
  const prompt=b.classList.contains('primary');
  try{
    await navigator.clipboard.writeText(code.textContent);
    $('.toast').textContent=prompt?(en?'Copied. Paste into your agent.':'已复制，粘贴给你的 Agent 即可'):(en?'Command copied':'命令已复制');
    const icon=b.querySelector('img');
    b.classList.add('done');
    icon.src='/assets/check.svg';
    clearTimeout(b.reset);
    b.reset=setTimeout(()=>{icon.src='/assets/copy.svg';b.classList.remove('done')},2000);
  }catch{
    const selection=window.getSelection();
    selection.selectAllChildren(code);
    $('.toast').textContent=en?'Selected. Copy manually.':'已选中，请手动复制';
  }
  $('.toast').hidden=false;
  clearTimeout(timer);timer=setTimeout(()=>$('.toast').hidden=true,2000);
};
for(const b of document.querySelectorAll('.next')) b.onclick=()=>{
  const both=document.querySelectorAll('.step');
  both.forEach(s=>s.hidden=!s.hidden);
  $('.step:not([hidden]) .next').focus({preventScroll:true});
};
function update() {
  const cli=$('[data-key=cli] [aria-pressed=true]');
  const skill=$('[data-key=skill] [aria-pressed=true]');
  const brew=cli.textContent==='Homebrew';
  const src=skill.dataset.cmd.split(' ').pop();
  const other=!src;
  $('[data-key=skill] + button').hidden=other;
  const cmd=other?'':brew ? skill.dataset.cmd : 'git clone https://github.com/Wangnov/skydive-cli.git && bash skydive-cli/install-skill.sh '+src;
  for(const [key,value] of [['cli',cli.dataset.cmd],['skill',cmd]]){
    const b=$('[data-key='+key+'] + .copy');
    if(b.firstElementChild.textContent!==value){
      b.firstElementChild.textContent=value;
      clearTimeout(b.reset);b.classList.remove('done');b.querySelector('img').src='/assets/copy.svg';
      if(!motion.matches)b.firstElementChild.animate([{opacity:0,transform:'translateY(4px)'},{opacity:1,transform:'none'}],{duration:220});
    }
    b.setAttribute('aria-label',(en?'Copy command ':'复制命令 ')+value);
  }
  $('#skillnote').textContent=other?(en?'If your agent supports skills, copy the skydive folder into its skills directory. Otherwise call the CLI directly.':'如果宿主支持 Skill，把 skydive 文件夹复制到它的技能目录即可。也可以直接调用 CLI。'):brew?(en?'Uses the Homebrew installation. Existing skills are preserved.':'使用 Homebrew 安装目录。已有 Skill 不会被覆盖。'):(en?'Run from a folder without a skydive-cli checkout. Restart your agent after installation.':'请在没有 skydive-cli 同名目录的位置运行，安装后重启 Agent 会话。');
}
for(const b of document.querySelectorAll('.switch button')) b.onclick=()=>{
  for(const item of b.parentElement.children)item.setAttribute('aria-pressed',String(item===b));
  update();
};
const motion=matchMedia('(prefers-reduced-motion: reduce)');
const hero=$('.hero'), sky=$('.sky'), lead=$('.lead'), down=$('.down');
let pending=false;
function paint(){
  pending=false;
  const h=hero.offsetHeight;
  const y=motion.matches?0:Math.min(h,Math.max(0,scrollY));
  const progress=y/h;
  sky.style.transform='translate3d(0,'+y*.29+'px,0) scale('+(1+progress*.13)+')';
  lead.style.translate='0 '+y*.09+'px';
  down.style.opacity=String(Math.max(0,1-progress*6));
}
function queue(){if(!pending){pending=true;requestAnimationFrame(paint)}}
addEventListener('scroll',queue,{passive:true});
addEventListener('resize',queue);
motion.addEventListener('change',queue);
paint();
if('IntersectionObserver' in window){
 const observer=new IntersectionObserver(items=>items.forEach(item=>{
   if(!item.isIntersecting)return;
   observer.unobserve(item.target);
   if(!motion.matches)item.target.animate([{opacity:0,transform:'translateY(24px)'},{opacity:1,transform:'none'}],{duration:660,easing:'cubic-bezier(.2,.7,.2,1)'});
 }),{threshold:.04});
 document.querySelectorAll('.sectionhead,.replay,.split>div,.split>h2').forEach(el=>observer.observe(el));
}
