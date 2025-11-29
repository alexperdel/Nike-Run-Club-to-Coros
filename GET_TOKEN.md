# How to Get Your Nike Run Club Access Token

Nike has changed their storage structure. Here are the updated methods to obtain your access token:

## Method 1: From Network Tab (RECOMMENDED)

1. **Open your browser** (Chrome, Firefox, Safari, etc.)
2. **Open Developer Tools** (F12 or Cmd+Option+I on Mac)
3. **Go to the "Network" tab**
4. **Check the "Preserve log" checkbox**
5. **Navigate to** https://www.nike.com/member/profile
6. **Sign in** to your Nike account
7. **In the Network filter**, type: `api.nike.com` or `unite`
8. **Look for a request** to `unite.nike.com` or `api.nike.com`
9. **Click on that request**
10. **Go to the "Headers" tab**
11. **Look for "Authorization"** in the Request Headers section
12. **Copy the value** that appears after `Bearer ` (don't include the word "Bearer")

The token looks something like this:
```
eyJhbGciOiJSUzI1NiIsImtpZCI6IjEifQ.eyJpZCI6IjEyMzQ1Njc4OTAiLCJ0eXBlIjoidXN...
```

## Method 2: From Application/Storage Tab

1. **Open Developer Tools** (F12)
2. **Go to the "Application" tab** (in Chrome) or "Storage" (in Firefox)
3. **In the left panel, expand "Local Storage"**
4. **Click on** `https://www.nike.com`
5. **Search through all keys** for something containing:
   - `unite`
   - `token`
   - `access_token`
   - `auth`
6. **Click on each one** and look for a JSON value containing the access_token
7. **Copy the access_token value**

## Method 3: From Session Storage

Similar to Method 2, but:
1. **Expand "Session Storage"** instead of Local Storage
2. **Follow the same steps**

## Method 4: From Cookies

1. **Go to "Application" tab > "Cookies"**
2. **Look for cookies from** `nike.com`
3. **Search for a cookie** containing `token` or `auth`

## Method 5: Using Console to Search

In the Console tab, try these commands one by one:

```javascript
// Attempt 1: Search in localStorage
Object.keys(localStorage).forEach(key => {
  console.log(key, localStorage.getItem(key));
});

// Attempt 2: Search in sessionStorage
Object.keys(sessionStorage).forEach(key => {
  console.log(key, sessionStorage.getItem(key));
});

// Attempt 3: Search for anything containing 'token'
Object.keys(localStorage).filter(k => k.toLowerCase().includes('token')).forEach(key => {
  console.log(key, localStorage.getItem(key));
});

// Attempt 4: Search different possible names
['unite', 'token', 'access_token', 'auth', 'nike', 'user'].forEach(name => {
  const value = localStorage.getItem(name);
  if (value) {
    console.log(name, value);
    try {
      const parsed = JSON.parse(value);
      console.log('Parsed:', parsed);
    } catch(e) {}
  }
});
```

## ⚠️ Important Note

The token expires after a few hours. If the script fails with a 401 error, you'll need to get a new token.

## 🎯 Once You Have the Token

Add it to your `.env` file:

```bash
NIKE_ACCESS_TOKEN=your_token_here
```

Then run:

```bash
source venv/bin/activate
python export_nike_to_coros.py
```

## 🔒 Security Note

**Never share your access token publicly!** This token gives access to your Nike account data. Keep it private and don't commit it to git (it's already in `.gitignore`).
