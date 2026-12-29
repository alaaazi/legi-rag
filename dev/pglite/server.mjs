// Postgres embarqué (PGlite + pgvector + unaccent), pour développer et tester sans Docker.
//   node dev/pglite/server.mjs PORT [dossier de données]     (sans dossier : base en mémoire, jetable)
// Toutes les connexions partagent une seule session : DATABASE_POOL_SIZE=1 et
// DATABASE_PREPARED_STATEMENTS=false sont nécessaires.
import { PGlite } from '@electric-sql/pglite'
import { PGLiteSocketServer } from '@electric-sql/pglite-socket'
import { vector } from '@electric-sql/pglite-pgvector'
import { unaccent } from '@electric-sql/pglite/contrib/unaccent'

const [port, dataDir] = process.argv.slice(2)
if (!port) {
  console.error('usage : node server.mjs PORT [dossier de données]')
  process.exit(1)
}
const db = await PGlite.create({ dataDir, extensions: { vector, unaccent } })
const server = new PGLiteSocketServer({ db, port: Number(port), host: '127.0.0.1' })
await server.start()
console.log(`ready ${port}`)
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, async () => {
    await server.stop()
    await db.close()
    process.exit(0)
  })
}
