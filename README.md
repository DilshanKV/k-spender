# K-Spender

Track daily expenses and split shared costs with friends. Everything is stored on your own device.

## Put it online with GitHub Pages

1. Sign in to GitHub and create a new **public** repository named `k-spender`.
2. On the repository page, choose **uploading an existing file** (or **Add file > Upload files**).
3. Drag in everything from this folder, including the `about` folder, not the folder itself and not the zip. Choose **Commit changes**.
4. Open **Settings > Pages**. Under **Build and deployment**, set **Source** to **Deploy from a branch**, pick `main` and `/ (root)`, then **Save**.
5. Wait a minute or two. The app is at `https://YOUR-USERNAME.github.io/k-spender/`.
6. The page that explains the app is at `https://YOUR-USERNAME.github.io/k-spender/about/`. Share this one with new people.

## Install it

- **Android:** open the address in Chrome, then **Settings > Install app** inside K-Spender, or the Chrome menu > **Add to Home screen**.
- **iPhone:** open the address in Safari, tap **Share**, then **Add to Home Screen**.
- **Windows or Mac:** open the address in Chrome or Edge and use the install icon in the address bar.

## Move your data

In the app you use now: **Settings > Save backup**. In the installed app: **Settings > Restore backup**.

Never upload a backup file to this repository. It is public, so anyone could read it.

## Visit counter

Opens are counted with GoatCounter (`kodehouse.goatcounter.com`). `count.js` is an unchanged copy of its script, under the ISC license. Expenses, names and groups are never sent. To leave out your own device: **Settings > Visit counter** in the app.

## Change the app

Edit `src/app.html` (the app) or `src/about.html` (the overview page), then run:

```
python tools/build.py
python tests/run_all.py
```

Do not edit `index.html` or `about/index.html` by hand. They are made by the build, and the browser blocks them if they are changed. More in `CLAUDE.md`.

Then commit and push, or upload the changed files. The installed app picks up the change the next time it opens online. Your data stays.
