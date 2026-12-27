// Loaded before a program under test: any use of the network ends in an error, and is noted.
import net from 'node:net'; import dns from 'node:dns';
const no = () => { process.stderr.write('NETWORK\n'); throw new Error('no network in tests'); };
globalThis.fetch = async () => no(); net.Socket.prototype.connect = no; dns.lookup = no;
