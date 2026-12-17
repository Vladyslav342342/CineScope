const editor=document.querySelector('#designer'), editButton=document.querySelector('#edit');
function toggleDesign(open){
  editor.hidden=!open;
  editButton.setAttribute('aria-expanded',String(open));
}
editButton.onclick=()=>editor.hidden?toggleDesign(true):editor.reset();
const ring=document.querySelector('#ring'),originalFrame=ring.dataset.frame;
editor.onchange=()=>ring.dataset.frame=editor.elements.frame.value;
editor.addEventListener('reset',()=>{toggleDesign(false);ring.dataset.frame=originalFrame;});
for(const [field,id] of [['portrait','face'],['cover','backdrop']]){
  const pic=document.getElementById(id),original=pic.getAttribute('src');
  const input=editor.elements[field],clear=editor.elements['clear_'+field];
  let preview;
  function show(src){
    if(preview)URL.revokeObjectURL(preview);
    preview=null;
    pic.hidden=!src;
    if(src)pic.src=src;else pic.removeAttribute('src');
  }
  input.onchange=()=>{
    clear.checked=false;
    const file=input.files[0];
    if(!file)return show(original);
    if(file.size>8388608){alert(editor.querySelector('p').textContent);input.value='';show(original);return;}
    const url=URL.createObjectURL(file);show(url);preview=url;
  };
  clear.onchange=()=>{input.value='';show(clear.checked?null:original);};
  editor.addEventListener('reset',()=>show(original));
}
