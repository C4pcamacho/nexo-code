const $ = id => document.getElementById(id);
const state = {lastResult:null,lastGoal:"",busy:false,toastTimer:null};
const labels = {input:"Percepción",understand:"Comprensión",memory:"Memoria",planning:"Planificación",coding:"Ingeniería",verification:"Verificación",safety:"Protección",learning:"Aprendizaje"};
const esc = value => String(value ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function api(path,options={}) {
  const response = await fetch(path,{cache:"no-store",headers:{"Content-Type":"application/json",...(options.headers||{})},...options});
  const data = await response.json().catch(()=>({error:"El servidor devolvió una respuesta no válida."}));
  if(!response.ok) throw new Error(data.error || `Error HTTP ${response.status}`);
  return data;
}
function toast(message){const node=$("toast");node.textContent=message;node.classList.add("show");clearTimeout(state.toastTimer);state.toastTimer=setTimeout(()=>node.classList.remove("show"),2600)}
function setConnection(online,detail=""){
  const dot=$("connection").querySelector(".status-dot");
  dot.classList.toggle("online",online);dot.classList.toggle("offline",!online);
  $("connection").querySelector("span").textContent=online?"Servidor conectado":"Servidor desconectado";
  $("sideDot").classList.toggle("online",online);$("sideDot").classList.toggle("offline",!online);
  $("sideStatus").textContent=online?"Sistema operativo":"Sin conexión";
  if(detail) $("workspace").textContent=detail;
}
async function health(){
  try{const data=await api("/api/health");setConnection(true,data.workspace||"");}
  catch(error){setConnection(false);console.warn("NEXO health:",error.message)}
}
const viewNames={chat:"CONVERSACIÓN",brain:"CEREBRO",workspace:"WORKSPACE",tasks:"MISIONES",git:"GIT"};
function go(view){
  if(!viewNames[view])return;
  document.querySelectorAll(".view").forEach(el=>el.classList.toggle("active",el.id===`view-${view}`));
  document.querySelectorAll(".nav-item").forEach(el=>el.classList.toggle("active",el.dataset.view===view));
  $("currentSection").textContent=viewNames[view];
  if(view==="git")loadGit();
  if(view==="brain")loadMemories();
  if(view==="workspace")loadTree();
  if(view==="tasks")loadTasks();
  window.scrollTo({top:0,behavior:"smooth"});
}
document.querySelectorAll("[data-view]").forEach(button=>button.addEventListener("click",()=>go(button.dataset.view)));
document.querySelectorAll("[data-go]").forEach(button=>button.addEventListener("click",()=>go(button.dataset.go)));

function addMessage(role,content,result=null){
  const article=document.createElement("article");
  article.className=`message ${role==="user"?"user-message":"assistant-message"}`;
  if(role==="user"){
    article.innerHTML=`<div class="message-body"><div class="message-meta"><span>MENSAJE</span><strong>TÚ</strong></div><div class="bubble"></div></div>`;
    article.querySelector(".bubble").textContent=content;
  }else{
    article.innerHTML=`<div class="avatar">N<span></span></div><div class="message-body"><div class="message-meta"><strong>NEXO</strong><span>PROCESAMIENTO LOCAL</span></div><div class="bubble"></div>${result?renderResult(result):""}</div>`;
    article.querySelector(".bubble").textContent=content;
  }
  $("conversation").appendChild(article);
  article.scrollIntoView({behavior:"smooth",block:"nearest"});
}
function renderResult(result){
  const activities=(result.activity||[]).slice(0,5);
  const plan=(result.plan||[]);
  const chips=`<div class="result-meta"><span class="result-chip">${activities.length} MÓDULOS ACTIVADOS</span><span class="result-chip">${(result.memory_matches||[]).length} RECUERDOS</span>${result.requires_approval?'<span class="result-chip warn">REQUIERE AUTORIZACIÓN</span>':""}</div>`;
  return `<div class="analysis-result"><div class="result-title">TRAZA DEL CIRCUITO</div><div class="result-summary">${result.requires_approval?"El sistema detectó una acción sensible. No se ejecutará.":"Solicitud procesada. El circuito ha generado una propuesta de trabajo."}</div><ol class="result-list">${plan.map(item=>`<li>${esc(item)}</li>`).join("")}</ol>${chips}</div>`;
}
function renderActivity(result){
  const activity=(result.activity||[]).slice(0,6);
  $("miniActivity").innerHTML=activity.length?activity.map(item=>`<div class="activity-row"><span>${esc(item.label||labels[item.id]||item.id)}</span><div class="activity-track"><i class="activity-fill" style="width:${Math.min(100,Math.round((item.activation||0)/2*100))}%"></i></div><span class="activity-value">${Number(item.activation||0).toFixed(2)}</span></div>`).join(""):'<p class="empty-hint">No se registró actividad.</p>';
  $("processTag").textContent="COMPLETADO";
  $("brainState").textContent=result.requires_approval?"Revisión necesaria":"Proceso completado";
  $("brainStateDetail").textContent=result.requires_approval?"Se detectó una solicitud sensible. No se ejecutó ninguna acción.":"El circuito procesó tu mensaje y preparó una propuesta.";
  $("brainModules").innerHTML=(result.activity||[]).map(item=>`<div class="module-item"><div class="module-top"><span>${esc(item.label||labels[item.id]||item.id)}</span><small>${Number(item.activation||0).toFixed(2)}</small></div><div class="module-track"><i style="width:${Math.min(100,Math.round((item.activation||0)/2*100))}%"></i></div></div>`).join("");
  $("brainPlan").innerHTML=(result.plan||[]).length?`<ol class="plan-list">${result.plan.map(item=>`<li>${esc(item)}</li>`).join("")}</ol>`:'<p class="empty-hint">No hay un plan disponible.</p>';
  const matches=result.memory_matches||[];
  $("miniMemories").innerHTML=matches.length?matches.slice(0,3).map(item=>`<div class="memory-mini-item">${esc(item.content)}</div>`).join(""):'<p class="empty-hint">No se encontraron recuerdos relacionados con este mensaje.</p>';
}
function setBusy(busy){
  state.busy=busy;$("sendButton").disabled=busy;$("sendButton").querySelector("span").textContent=busy?"Procesando":"Enviar";
  $("brainState").textContent=busy?"Procesando solicitud…":"En espera";
  $("brainStateDetail").textContent=busy?"Las señales están recorriendo el circuito cognitivo.":"El circuito está preparado para recibir una solicitud.";
}
async function sendMessage(text){
  const goal=String(text||"").trim();if(!goal||state.busy)return;
  $("suggestions").style.display="none";
  addMessage("user",goal);$("messageInput").value="";resizeComposer();setBusy(true);
  try{
    const result=await api("/api/brain/think",{method:"POST",body:JSON.stringify({goal})});
    state.lastResult=result;state.lastGoal=goal;
    const matches=result.memory_matches||[];
    let reply="He recibido tu mensaje y lo he procesado con mi circuito cognitivo local. ";
    if(matches.length)reply+=`Encontré ${matches.length} recuerdo(s) que podrían estar relacionados. `;
    if(result.requires_approval)reply+="La solicitud contiene una acción sensible, así que queda detenida y requiere autorización explícita. ";
    reply+="A continuación puedes ver los módulos que se activaron y el plan que propongo. Todavía no genero respuestas abiertas como un LLM ni ejecuto acciones.";
    addMessage("assistant",reply,result);renderActivity(result);
    if(matches.length)toast("Proceso completado · memoria relacionada encontrada");
  }catch(error){
    addMessage("assistant",`No pude procesar el mensaje: ${error.message}. Comprueba que el servidor local siga activo.`);
    $("brainState").textContent="Error de proceso";$("brainStateDetail").textContent=error.message;
    toast("No se pudo procesar el mensaje");
  }finally{setBusy(false)}
}
$("chatForm").addEventListener("submit",event=>{event.preventDefault();sendMessage($("messageInput").value)});
$("messageInput").addEventListener("input",resizeComposer);
$("messageInput").addEventListener("keydown",event=>{if(event.key==="Enter"&&!event.shiftKey){event.preventDefault();$("chatForm").requestSubmit()}});
function resizeComposer(){const el=$("messageInput");el.style.height="auto";el.style.height=Math.min(el.scrollHeight,130)+"px"}
document.querySelectorAll("[data-prompt]").forEach(button=>button.addEventListener("click",()=>sendMessage(button.dataset.prompt)));
$("clearChat").addEventListener("click",()=>{
  $("conversation").innerHTML=`<article class="message assistant-message welcome-message"><div class="avatar">N<span></span></div><div class="message-body"><div class="message-meta"><strong>NEXO</strong><span>NUEVA CONVERSACIÓN</span></div><div class="bubble"><p>Conversación reiniciada. Estoy listo para recibir una nueva solicitud.</p><p class="message-note">Motor cognitivo experimental · sin modelo generativo conectado.</p></div></div></article>`;
  $("suggestions").style.display="flex";state.lastResult=null;state.lastGoal="";$("miniActivity").innerHTML='<p class="empty-hint">Cuando envíes un mensaje, aquí aparecerán los módulos activados.</p>';$("miniMemories").innerHTML='<p class="empty-hint">Todavía no hay recuerdos asociados a esta conversación.</p>';$("processTag").textContent="SIN DATOS";$("brainState").textContent="En espera";$("brainStateDetail").textContent="El circuito está preparado para recibir una solicitud.";toast("Nueva conversación");
});

async function loadTree(){
  try{
    const data=await api("/api/tree");$("workspace").textContent=data.workspace||"Workspace local";
    $("fileList").innerHTML=data.files.length?data.files.map(file=>`<button class="file-item" data-path="${esc(file.path)}"><strong>${esc(file.path)}</strong><small>${(file.size/1024).toFixed(1)} KB · ${esc(file.ext||"archivo")}</small></button>`).join(""):'<p class="empty-hint">Workspace vacío. Copia un proyecto dentro de la carpeta workspace.</p>';
    document.querySelectorAll(".file-item").forEach(button=>button.addEventListener("click",()=>readFile(button.dataset.path)));
  }catch(error){$("fileList").textContent=error.message}
}
async function readFile(path){
  $("fileName").textContent=path;$("fileContent").textContent="Leyendo…";
  try{const data=await api("/api/file?path="+encodeURIComponent(path));$("fileContent").textContent=data.content;$("fileSize").textContent=data.content.length+" caracteres"}
  catch(error){$("fileContent").textContent=error.message}
}
$("refresh").addEventListener("click",loadTree);
async function analyzeBrain(){
  $("analysisResults").innerHTML='<p class="empty-hint">Analizando archivos del workspace…</p>';
  try{
    const data=await api("/api/brain/analyze");
    $("analysisResults").innerHTML=data.findings.map(item=>`<article class="finding ${esc(item.level)}"><strong>${esc(item.title)}</strong><p>${esc(item.detail)}</p>${item.items?item.items.map(x=>`<p>${esc(x.file)} · línea ${esc(x.line)}: ${esc(x.message)}</p>`).join(""):""}</article>`).join("")+`<article class="finding"><strong>Próximos pasos sugeridos</strong><p>${(data.suggestions||[]).map(esc).join(" · ")}</p></article>`;
    toast("Auditoría estática completada");
  }catch(error){$("analysisResults").textContent=error.message}
}
$("analyze").addEventListener("click",analyzeBrain);

async function loadTasks(){
  try{
    const data=await api("/api/tasks");$("taskCount").textContent=`${data.tasks.length} MISIONES`;
    $("taskList").innerHTML=data.tasks.length?data.tasks.map(task=>`<article class="task-item"><div class="task-top"><strong>#${task.id} · ${esc(task.title)}</strong><select data-id="${task.id}" aria-label="Estado de misión ${task.id}"><option value="pending" ${task.status==="pending"?"selected":""}>Pendiente</option><option value="doing" ${task.status==="doing"?"selected":""}>En curso</option><option value="done" ${task.status==="done"?"selected":""}>Completada</option></select></div><p>${esc(task.description)}</p><small>${esc(task.created_at)}</small></article>`).join(""):'<p class="empty-hint">Todavía no hay misiones. Crea la primera arriba.</p>';
    document.querySelectorAll(".task-item select").forEach(select=>select.addEventListener("change",async()=>{try{await api("/api/tasks/status",{method:"POST",body:JSON.stringify({id:select.dataset.id,status:select.value})});toast("Estado de misión actualizado")}catch(error){toast(error.message)}}));
  }catch(error){$("taskList").textContent=error.message}
}
$("taskForm").addEventListener("submit",async event=>{
  event.preventDefault();
  try{await api("/api/tasks",{method:"POST",body:JSON.stringify({title:$("taskTitle").value,description:$("taskDescription").value})});$("taskForm").reset();await loadTasks();toast("Misión creada")}
  catch(error){toast(error.message)}
});
async function loadGit(){
  try{
    const status=await api("/api/git/status");$("gitStatus").textContent=status.available?(status.stdout||status.stderr||"Sin información de Git"):status.error;
    const diff=await api("/api/git/diff");$("gitDiff").textContent=diff.available?(diff.stdout||"Sin cambios en el diff."):diff.error;
  }catch(error){$("gitStatus").textContent=error.message}
}
$("gitRefresh").addEventListener("click",loadGit);
async function loadMemories(){
  try{
    const data=await api("/api/brain/memories");
    $("memoryList").innerHTML=data.memories.length?data.memories.map(memory=>`<article class="memory-item"><p>${esc(memory.content)}</p><small>${esc(memory.category)} · ${esc(memory.created_at)}</small></article>`).join(""):'<p class="empty-hint">Aún no hay recuerdos guardados.</p>';
  }catch(error){$("memoryList").textContent=error.message}
}
$("memoryForm").addEventListener("submit",async event=>{
  event.preventDefault();
  try{await api("/api/brain/memories",{method:"POST",body:JSON.stringify({content:$("memoryText").value,category:"project"})});$("memoryForm").reset();await loadMemories();toast("Recuerdo guardado en la memoria local")}
  catch(error){toast(error.message)}
});

health();loadTree();loadTasks();loadMemories();
setInterval(health,12000);
if("serviceWorker" in navigator){
  window.addEventListener("load",async()=>{
    try{const registration=await navigator.serviceWorker.register("/sw.js?v=031");registration.update().catch(()=>{});}
    catch(error){console.warn("Service worker:",error)}
  });
}
