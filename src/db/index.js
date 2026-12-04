import Dexie from 'dexie'

/**
 * Lokale Datenbank (IndexedDB) von PocketCAS.
 *
 * tasks:  das Heft, gleiche Felder wie am Server (camelCase)
 * outbox: Änderungen, die noch zum Server müssen (create | update | delete), in Reihenfolge
 */
export const db = new Dexie('pocketcas')

db.version(1).stores({
  tasks: 'id, updatedAt, command, inputSource',
  outbox: '++seq, taskId',
})
