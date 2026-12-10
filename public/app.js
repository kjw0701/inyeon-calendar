const byId = id => document.getElementById(id)
const form = document.querySelector('form')
const statusLine = document.querySelector('.status')
const button = form.querySelector('button')
byId('date').max = new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Seoul'}).format(new Date())
form.addEventListener('input',()=>{byId('result').hidden=true;statusLine.textContent=''})
form.addEventListener('submit',async event=>{
  event.preventDefault()
  const input = Object.fromEntries(new FormData(form))
  button.disabled=true
  for(const field of form.querySelectorAll('input'))field.disabled=true
  statusLine.textContent='가까운 인연의 시기를 살펴보고 있어요…'
  byId('result').hidden=true
  try {
    const response=await fetch('/api/reading',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)})
    const result=await response.json()
    if(!response.ok)throw new Error(result.error)
    for(const name of ['period','person','scene','basis','source'])byId(name).textContent=result[name]
    byId('chart').textContent=['연주','월주','일주'].map((name,i)=>name+' '+result.chart[i]).join('  ·  ')
    byId('portrait').src='/'+input.partner+'.png'
    byId('result').hidden=false
    byId('result').focus()
    statusLine.textContent=''
  } catch(error){statusLine.textContent=error instanceof TypeError?'서버 연결을 확인한 뒤 다시 시도해 주세요.':error.message}
  finally{button.disabled=false;for(const field of form.querySelectorAll('input'))field.disabled=false}
})
