// Saving and loading the journey. The game saves itself on the trail, and
// erases the save when the journey ends, win or lose.
//
// Saves go to this page's private cloud storage when it's available (so they
// follow you between devices), with the browser's own storage as a backup.

const KEY = 'caravan-trail-save';
const VERSION = 1;

let dbPromise = null;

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
        if (data) {
            localStorage.setItem(KEY, JSON.stringify(data));
        } else {
            localStorage.removeItem(KEY);
        }
    } catch (error) {
        // Storage can be unavailable (private browsing); the cloud save still works
    }
}

const valid = (data) => data && data.version === VERSION && data.state;

export async function load() {
    const doc = await cloud();

    if (doc) {
        try {
            const snapshot = await doc.get();

            if (snapshot.exists) {
                const data = snapshot.data();
                return valid(data) ? JSON.parse(data.state) : null;
            }
        } catch (error) {
            // Fall back to the browser's copy
        }
    }

    const local = readLocal();
    return valid(local) ? JSON.parse(local.state) : null;
}

export async function exists() {
    return Boolean(await load());
}

export async function store(state) {
    const data = { version: VERSION, state: JSON.stringify(state), saved: Date.now() };
    writeLocal(data);

    const doc = await cloud();

    if (doc) {
        try {
            await doc.set(data);
        } catch (error) {
            // The browser copy is still there
        }
    }
}

export async function erase() {
    writeLocal(null);

    const doc = await cloud();

    if (doc) {
        try {
            await doc.set({ version: 0 });
        } catch (error) {
            // Nothing more to do
        }
    }
}
