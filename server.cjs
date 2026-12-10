const http = require('node:http')
const fs = require('node:fs/promises')
const path = require('node:path')
const { Solar } = require('lunar-javascript')

const today = () => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Seoul' }).format(new Date())
const branches = '子丑寅卯辰巳午未申酉戌亥'
const partners = '丑子亥戌酉申未午巳辰卯寅'
const elements = ['목','화','토','금','수']
const people = [
  '새로운 취미를 즐기고 먼저 말을 건네는 사람', '웃음이 많고 작은 성취도 함께 기뻐하는 사람',
  '약속을 소중히 여기고 이야기를 차분히 들어주는 사람', '취향이 뚜렷하고 작은 변화도 잘 알아보는 사람',
  '호기심이 깊고 대화를 편안하게 이어가는 사람'
]
const scenes = ['같은 관심사로 모인 작은 수업','함께 준비하는 모임','단골 공간에서의 재회','취향을 나누는 전시','책이나 음악을 나누는 자리']
function pillars(date) {
  const [y,m,d] = date.split('-').map(Number)
  // The library uses Beijing solar-term tables. 11:00 corresponds to noon in Korea.
  return Solar.fromYmdHms(y,m,d,11,0,0).getLunar().getEightChar()
}
function reading(date, partner) {
  const natal = pillars(date)
  const current = today()
  let ref = new Date(current+'T12:00:00Z')
  const target = partners[branches.indexOf(natal.getDay()[1])]
  // The first upcoming month whose branch forms a six-harmony pair with the natal day branch.
  for (let offset=0; offset<=12; offset++) {
    const day = ref.toISOString().slice(0,10)
    const month = pillars(day).getMonth()
    if (month[1] !== target) {
      const [year, monthNumber, dayNumber] = day.split('-').map(Number)
      const nextTerm = Solar.fromYmdHms(year,monthNumber,dayNumber,11,0,0).getLunar().getNextJie().getSolar()
      ref = new Date(nextTerm.toYmd()+'T12:00:00Z')
      ref.setUTCDate(ref.getUTCDate()+1)
      continue
    }
    const index = Math.floor('甲乙丙丁戊己庚辛壬癸'.indexOf(month[0])/2)
    return { period:ref.getUTCFullYear()+'년 '+(ref.getUTCMonth()+1)+'월 무렵',
      chart:[natal.getYear(),natal.getMonth(),natal.getDay()],month,partner,
      person:people[index]+'와 '+(partner==='man'?'남자친구':'여자친구')+'로 가까워지는 모습을 그려볼 수 있어요.',
      scene:scenes[index]+'에서 자연스럽게 말을 건네 보세요.',
      basis:'일지 '+natal.getDay()[1]+'와 월지 '+target+'가 육합을 이루는 달이에요. 월간의 '+elements[index]+' 기운을 상대의 분위기로 풀었어요.' }
  }
  throw new Error('calendar')
}
async function interpret(base) {
  const key = process.env.GEMINI_API_KEY?.trim()
  if (!key) return {...base, source:'기본 명리 풀이'}
  try {
    const model=encodeURIComponent(process.env.GEMINI_MODEL || 'gemini-3.5-flash')
    const response=await fetch('https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent',{
      method:'POST',signal:AbortSignal.timeout(25000),headers:{'Content-Type':'application/json','x-goog-api-key':key},
      body:JSON.stringify({contents:[{parts:[{text:'친절한 한국어 연애 명리 해설. 제공된 시기와 간지를 유지하고 일지 육합과 월간의 오행을 바탕으로 선택한 연인(man 남자친구, woman 여자친구)의 성향, 만남의 상황, 명리 근거를 각각 구체적인 1~2문장으로 표현하세요. 미래는 가능성으로 표현하고 시주를 추정하지 마세요. '+JSON.stringify(base)}]}],
      generationConfig:{responseMimeType:'application/json',responseSchema:{type:'OBJECT',properties:{person:{type:'STRING'},scene:{type:'STRING'},basis:{type:'STRING'}},required:['person','scene','basis']}}})
    })
    if (!response.ok) throw new Error('upstream')
    const body=await response.json()
    const data=JSON.parse(body.candidates[0].content.parts.filter(p=>!p.thought).map(p=>p.text).join(''))
    if (!['person','scene','basis'].every(k=>typeof data[k]==='string' && data[k].trim().length)) throw new Error('response')
    return {...base,person:data.person,scene:data.scene,basis:data.basis,source:'Gemini 명리 풀이'}
  } catch { return {...base,source:'기본 명리 풀이 · Gemini 일시 연결 실패'} }
}
const assets={'/':['index.html','text/html; charset=utf-8'],'/style.css':['style.css','text/css'],'/app.js':['app.js','text/javascript'],'/man.png':['man.png','image/png'],'/woman.png':['woman.png','image/png']}
http.createServer(async(req,res)=>{
  function send(code,data) {res.writeHead(code,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(data))}
  try {
    if(req.method==='GET' && Object.hasOwn(assets,req.url)){
      const [file,type]=assets[req.url]
      const bytes=await fs.readFile(path.join(__dirname,'public',file))
      res.writeHead(200,{'Content-Type':type,'X-Content-Type-Options':'nosniff'});return res.end(bytes)
    }
    if(req.method!=='POST'||req.url!=='/api/reading')return send(404,{error:'경로를 찾을 수 없어요.'})
    if(!req.headers['content-type']?.startsWith('application/json'))return send(415,{error:'JSON 형식이 필요해요.'})
    let raw=''
    for await(const chunk of req){raw+=chunk;if(raw.length>1024)return send(413,{error:'요청이 너무 커요.'})}
    let data
    try {data=JSON.parse(raw)} catch {return send(400,{error:'입력을 확인해 주세요.'})}
    const date=data?.date
    const parsed=new Date(date+'T12:00:00Z')
    if(typeof date!=='string'||!/^\d{4}-\d\d-\d\d$/.test(date)||!Number.isFinite(+parsed)||parsed.toISOString().slice(0,10)!==date||date<'1900-01-01'||date>today()||!['man','woman'].includes(data?.partner))return send(400,{error:'양력 생년월일과 원하는 인연을 확인해 주세요.'})
    send(200,await interpret(reading(date,data.partner)))
  } catch {send(500,{error:'풀이를 준비하지 못했어요. 잠시 후 다시 시도해 주세요.'})}
}).listen(Number(process.env.PORT||3000),process.env.HOST||'127.0.0.1',()=>console.log('인연력 서버가 시작되었습니다.'))
