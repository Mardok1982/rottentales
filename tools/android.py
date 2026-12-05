"""Sistema la cartella android/ creata da «npx cap add android»:
solo orizzontale, schermo intero, audio senza tocco, icone e fondo blu all'avvio.

Uso (dalla cartella del progetto):  python3 tools/android.py
"""
import os, re, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'android', 'app', 'src', 'main')
BLU = '#FF04162A'

# 1. solo orizzontale (anche capovolto), niente rotazione in verticale
man = os.path.join(APP, 'AndroidManifest.xml')
s = open(man).read()
if 'screenOrientation' not in s:
    s = s.replace('<activity', '<activity\n            android:screenOrientation="sensorLandscape"', 1)
s = re.sub(r'android:configChanges="[^"]*"', 'android:configChanges="orientation|keyboardHidden|keyboard|screenSize|locale|smallestScreenSize|screenLayout|uiMode|navigation"', s, count=1)
open(man, 'w').write(s)

# 2. schermo intero immersivo e audio che parte senza tocco
act = glob.glob(os.path.join(APP, 'java', '**', 'MainActivity.java'), recursive=True)[0]
pkg = re.search(r'package ([\w.]+);', open(act).read()).group(1)
open(act, 'w').write(f'''package {pkg};

import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {{
    @Override
    public void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getBridge().getWebView().getSettings().setMediaPlaybackRequiresUserGesture(false);
        nascondiBarre();
    }}

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {{
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) nascondiBarre();
    }}

    private void nascondiBarre() {{
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        View decor = getWindow().getDecorView();
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), decor);
        c.hide(WindowInsetsCompat.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
    }}
}}
''')

# 3. icone
icona = Image.open(os.path.join(ROOT, 'res', 'icona.png')).convert('RGB')
for d, n in (('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)):
    for nome in ('ic_launcher.png', 'ic_launcher_round.png', 'ic_launcher_foreground.png'):
        p = os.path.join(APP, 'res', f'mipmap-{d}', nome)
        if os.path.exists(p) or nome != 'ic_launcher_foreground.png':
            os.makedirs(os.path.dirname(p), exist_ok=True)
            m = n if nome != 'ic_launcher_foreground.png' else int(n * 108 / 48)
            img = icona.resize((m, m), Image.LANCZOS)
            img.save(p)
for p in glob.glob(os.path.join(APP, 'res', 'mipmap-anydpi-v26', '*.xml')):
    os.remove(p)

# 4. fondo blu SMGAME all'avvio, niente lampo bianco
for d in glob.glob(os.path.join(APP, 'res', 'drawable*')):
    for f in glob.glob(os.path.join(d, 'splash.png')):
        Image.new('RGB', Image.open(f).size, (4, 22, 42)).save(f)
open(os.path.join(APP, 'res', 'values', 'colors.xml'), 'w').write(
    f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="colorPrimary">{BLU}</color>\n'
    f'    <color name="colorPrimaryDark">{BLU}</color>\n    <color name="colorAccent">{BLU}</color>\n</resources>\n')
# 5. SDK 35 per la libreria degli acquisti (Google Play Billing)
vg = os.path.join(ROOT, 'android', 'variables.gradle')
if os.path.exists(vg):
    t = open(vg).read()
    import re as _re
    t = _re.sub(r'compileSdkVersion\s*=\s*\d+', 'compileSdkVersion = 35', t)
    t = _re.sub(r'minSdkVersion\s*=\s*\d+', 'minSdkVersion = 23', t)
    open(vg, 'w').write(t)
gp = os.path.join(ROOT, 'android', 'gradle.properties')
with open(gp, 'a') as f:
    f.write('\nandroid.suppressUnsupportedCompileSdk=35\n')
print('android sistemato:', pkg)
