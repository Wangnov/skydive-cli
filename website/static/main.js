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
  const code=b.querySelector('code');
  try{
    await navigator.clipboard.writeText(code.textContent);
    $('.toast').textContent=en?'Copied':'命令已复制';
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
  const cmd=brew ? skill.dataset.cmd : 'git clone https://github.com/Wangnov/skydive-cli.git && bash skydive-cli/install-skill.sh '+src;
  for(const [key,value] of [['cli',cli.dataset.cmd],['skill',cmd]]){
    const b=$('[data-key='+key+'] + .copy');
    b.querySelector('code').textContent=value;
    b.setAttribute('aria-label',(en?'Copy command ':'复制命令 ')+value);
  }
  $('#skillnote').textContent=brew?(en?'Uses the Homebrew installation. Existing skills are preserved.':'使用 Homebrew 安装目录。已有 Skill 不会被覆盖。'):(en?'Run from a folder without a skydive-cli checkout. Restart your agent after installation.':'请在没有 skydive-cli 同名目录的位置运行，安装后重启 Agent 会话。');
}
for(const b of document.querySelectorAll('.switch button')) b.onclick=()=>{
  for(const item of b.parentElement.children)item.setAttribute('aria-pressed',String(item===b));
  update();
};
