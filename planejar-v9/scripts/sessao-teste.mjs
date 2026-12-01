// Cria sessões de teste do Better Auth sem e-mail: gera o SQL (tabelas user e session)
// e um JSON com o cookie de cada conta. SÓ para Worker de teste, nunca para o real.
// Uso: node scripts/sessao-teste.mjs <arquivo .prod.vars> <saida.sql> <saida.json> <email1,email2,...>
// Aplique o SQL com: wrangler d1 execute DB --remote --file <saida.sql>
import crypto from 'node:crypto'
import fs from 'node:fs'

const [varsFile, outSql, outJson, emails] = process.argv.slice(2)
if (!varsFile || !outSql || !outJson || !emails) {
  console.error('uso: node sessao-teste.mjs <.prod.vars> <saida.sql> <saida.json> <email1,email2,...>')
  process.exit(1)
}
const achou = fs.readFileSync(varsFile, 'utf8').match(/^BETTER_AUTH_SECRET=(.*)$/m)
if (!achou) {
  console.error('BETTER_AUTH_SECRET não encontrado em ' + varsFile)
  process.exit(1)
}
const secret = achou[1].trim().replace(/^["']|["']$/g, '')
const contas = emails.split(',').map((e) => e.trim()).filter(Boolean)
const now = Date.now()
const exp = now + 2 * 86400e3 // sessões valem 2 dias
const aspas = (s) => s.replace(/'/g, "''")
let sql = ''
const sessoes = []
contas.forEach((email, i) => {
  const n = i + 1
  const token = crypto.randomBytes(24).toString('base64url')
  sql += `INSERT INTO user (id,name,email,email_verified,created_at,updated_at) VALUES ('qa-user-${n}','[QA] Teste ${n}','${aspas(email)}',1,${now},${now});\n`
  sql += `INSERT INTO session (id,expires_at,token,created_at,updated_at,user_id) VALUES ('qa-sess-${n}',${exp},'${token}',${now},${now},'qa-user-${n}');\n`
  const sig = crypto.createHmac('sha256', secret).update(token).digest('base64')
  sessoes.push({ email, cookie: '__Secure-better-auth.session_token=' + encodeURIComponent(`${token}.${sig}`) })
})
fs.writeFileSync(outSql, sql)
fs.writeFileSync(outJson, JSON.stringify(sessoes), { mode: 0o600 })
fs.chmodSync(outJson, 0o600) // writeFileSync não muda o modo de um arquivo que já existia
console.log(`${contas.length} sessões: ${outSql}, ${outJson} (modo 600)`)
