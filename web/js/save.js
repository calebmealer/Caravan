// Saving and loading the journey. The game saves itself on the trail, and
// erases the save when the journey ends, win or lose.
//
// Saves go to this page's private cloud storage when it's available (so they
// follow you between devices), with the browser's own storage as a backup.
// Every save is stamped with the time, and loading takes whichever copy is
// newest, so a cloud copy that fell behind (say, while offline) can't win.
// Erasing writes a stamped "nothing here" rather than just deleting, so an old
// copy somewhere can't bring a finished journey back.

const KEY = 'caravan-trail-save';
const VERSION = 1;

let dbPromise = null;
let cloudWrites = Promise.resolve();

function cloud() {
    if (!dbPromise) {
        dbPromise = (async () => {
            try {
                if (!window.claude || !window.claude.use) return null;

                const [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]);
                const id = user ? await user.id() : null;
                return db && id ? db.doc(`data/users/${id}/save`) : null;
            } catch (error) {
                return null;
            }
        })();
    }

    return dbPromise;
}

function readLocal() {
    try {
        const raw = localStorage.getItem(KEY);
        return raw ? JSON.parse(raw) : null;
    } catch (error) {
        return null;
    }
}

function writeLocal(data) {
    try {
        localStorage.setItem(KEY, JSON.stringify(data));
    } catch (error) {
        // Storage can be unavailable (private browsing); the cloud save still works
    }
}

async function readCloud() {
    const doc = await cloud();

    if (!doc) return null;

    try {
        const snapshot = await doc.get();
        return snapshot.exists ? snapshot.data() : null;
    } catch (error) {
        return null;
    }
}

// The journey in a saved copy, or null if it's missing, erased, or damaged
function journeyIn(data) {
    if (!data || data.version !== VERSION || typeof data.state !== 'string') return null;

    try {
        const state = JSON.parse(data.state);
        const looksRight = state && Array.isArray(state.crew) && state.crew.length > 0 && Array.isArray(state.goods) &&
            Number.isFinite(state.miles) && Number.isInteger(state.nextLandmark) && Number.isFinite(state.day);
        return looksRight ? state : null;
    } catch (error) {
        return null;
    }
}

const stamp = (data) => (data && Number.isFinite(data.saved) ? data.saved : 0);

export async function load() {
    const [remote, local] = await Promise.all([readCloud(), Promise.resolve(readLocal())]);

    // The newest copy decides, even if it says the journey was erased
    const newest = stamp(remote) >= stamp(local) ? remote || local : local;
    return journeyIn(newest);
}

// The saved journey, for the title screen to offer: like load(), but it doesn't wait long
// on the cloud copy (the browser's own copy will do if the cloud is slow)
export async function peek(patience = 3000) {
    try {
        const local = readLocal();
        const slow = new Promise((resolve) => setTimeout(() => resolve(undefined), patience));
        const remote = await Promise.race([readCloud(), slow]);
        const newest = remote !== undefined && stamp(remote) >= stamp(local) ? remote || local : local;
        return journeyIn(newest);
    } catch (error) {
        return null;
    }
}

export async function exists() {
    try {
        return Boolean(await load());
    } catch (error) {
        return false;
    }
}

// Cloud writes go one after another, so an older save can't land after a newer one
function writeCloud(data) {
    cloudWrites = cloudWrites.then(async () => {
        const doc = await cloud();

        if (doc) await doc.set(data);
    }).catch(() => {
        // The browser copy is still there
    });

    return cloudWrites;
}

export function store(state) {
    const data = { version: VERSION, state: JSON.stringify(state), saved: Date.now() };
    writeLocal(data);
    return writeCloud(data);
}

export function erase() {
    const data = { version: 0, saved: Date.now() };
    writeLocal(data);
    return writeCloud(data);
}
