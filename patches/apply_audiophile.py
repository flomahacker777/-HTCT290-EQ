#!/usr/bin/env python3
"""Apply the audiophile tuning update to the unpacked HT-CT290 EQ Android project."""
from pathlib import Path
import sys

project = Path(sys.argv[1]).resolve()
java = project / "app/src/main/java/com/htct290/eq"
main_file = java / "MainActivity.java"
service_file = java / "EqualizerService.java"
presets_file = java / "Presets.java"

presets_file.write_text(r'''package com.htct290.eq;

final class Presets {
    static final int BAND_COUNT = 10;
    static final int[] FREQUENCIES = {32, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000};
    static final int REFERENCE_INDEX = 1;

    static final class Preset {
        final String name;
        final String subtitle;
        final float[] gains;
        // Safety margin used only when the EQ curve contains positive gain.
        final float headroom;

        Preset(String name, String subtitle, float[] gains, float headroom) {
            this.name = name;
            this.subtitle = subtitle;
            this.gains = gains;
            this.headroom = headroom;
        }
    }

    static final Preset[] ALL = {
        new Preset("Hi-Fi Balance", "Мягкая коррекция: чище низ, меньше мути, естественная середина и спокойный верх.",
                new float[]{-1.5f, -1.0f, -0.5f, -0.5f, 0.0f, 0.0f, 0.5f, 0.5f, 0.0f, -0.5f}, 1.0f),
        new Preset("Reference", "Нулевая коррекция. Контрольная точка для честного сравнения.",
                new float[]{0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f}, 1.0f),
        new Preset("Vocal Detail", "Разборчивый вокал и диалоги без агрессивного подъёма высоких частот.",
                new float[]{-2.0f, -1.5f, -1.0f, -0.5f, 0.0f, 0.5f, 1.0f, 0.5f, 0.0f, -0.5f}, 1.0f),
        new Preset("Warm & Smooth", "Сглаженная верхняя середина и ВЧ для долгого, ненавязчивого прослушивания.",
                new float[]{-1.0f, -0.5f, 0.0f, 0.0f, 0.0f, -0.5f, -0.8f, -1.0f, -1.5f, -2.0f}, 1.0f),
        new Preset("Sub Control", "Убирает избыток самого низа и мидбаса, сохраняя читаемость басовой линии.",
                new float[]{-3.0f, -2.0f, -1.5f, -1.0f, -0.5f, 0.0f, 0.2f, 0.2f, 0.0f, -0.5f}, 1.0f),
        new Preset("Low Volume", "Умеренная компенсация воспринимаемого баса и присутствия на тихой громкости.",
                new float[]{-1.0f, 0.8f, 0.5f, -0.5f, -0.5f, 0.0f, 0.5f, 0.5f, 0.0f, -0.5f}, 1.0f)
    };

    static float interpolateGain(float frequency, float[] gains) {
        if (frequency <= FREQUENCIES[0]) return gains[0];
        int last = FREQUENCIES.length - 1;
        if (frequency >= FREQUENCIES[last]) return gains[last];
        for (int i = 0; i < last; i++) {
            float f1 = FREQUENCIES[i];
            float f2 = FREQUENCIES[i + 1];
            if (frequency >= f1 && frequency <= f2) {
                float t = (float) (Math.log(frequency / f1) / Math.log(f2 / f1));
                return gains[i] + (gains[i + 1] - gains[i]) * t;
            }
        }
        return 0f;
    }

    static float getRequiredPreamp(float[] gains, float safetyMarginDb) {
        float peakBoost = 0f;
        for (float gain : gains) peakBoost = Math.max(peakBoost, gain);
        return peakBoost > 0f ? peakBoost + safetyMarginDb : 0f;
    }

    private Presets() {}
}
''', encoding="utf-8")

curve_file = java / "EqCurveView.java"
curve_file.write_text(r'''package com.htct290.eq;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Typeface;
import android.view.View;

public final class EqCurveView extends View {
    private final Paint grid = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint axis = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint curve = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint point = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint label = new Paint(Paint.ANTI_ALIAS_FLAG);
    private float[] gains = new float[Presets.BAND_COUNT];

    public EqCurveView(Context context) {
        super(context);
        float density = getResources().getDisplayMetrics().density;
        grid.setColor(0x334E6070);
        grid.setStrokeWidth(1f * density);
        grid.setStyle(Paint.Style.STROKE);
        axis.setColor(0x887D91A3);
        axis.setStrokeWidth(1f * density);
        curve.setColor(0xFFA7F3D0);
        curve.setStrokeWidth(2.4f * density);
        curve.setStyle(Paint.Style.STROKE);
        curve.setStrokeCap(Paint.Cap.ROUND);
        curve.setStrokeJoin(Paint.Join.ROUND);
        fill.setColor(0x2638C99A);
        fill.setStyle(Paint.Style.FILL);
        point.setColor(0xFFA7F3D0);
        label.setColor(0xFF91A0AE);
        label.setTextSize(10f * density);
        label.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        setMinimumHeight((int) (140f * density));
    }

    public void setGains(float[] values) {
        if (values == null || values.length != Presets.BAND_COUNT) return;
        gains = values.clone();
        invalidate();
    }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        float density = getResources().getDisplayMetrics().density;
        float left = getPaddingLeft() + 34f * density;
        float right = getWidth() - getPaddingRight() - 8f * density;
        float top = getPaddingTop() + 8f * density;
        float bottom = getHeight() - getPaddingBottom() - 24f * density;
        if (right <= left || bottom <= top) return;

        for (int db = -6; db <= 6; db += 3) {
            float y = mapY(db, top, bottom);
            canvas.drawLine(left, y, right, y, db == 0 ? axis : grid);
            String text = db > 0 ? "+" + db : String.valueOf(db);
            canvas.drawText(text, getPaddingLeft(), y + 3.5f * density, label);
        }

        float[] ticks = {32f, 1000f, 16000f};
        String[] names = {"32 Hz", "1 kHz", "16 kHz"};
        for (int i = 0; i < ticks.length; i++) {
            float x = mapX(ticks[i], left, right);
            canvas.drawLine(x, top, x, bottom, grid);
            float width = label.measureText(names[i]);
            float tx = Math.max(left, Math.min(right - width, x - width / 2f));
            canvas.drawText(names[i], tx, getHeight() - 5f * density, label);
        }

        Path line = new Path();
        Path area = new Path();
        for (int i = 0; i < Presets.BAND_COUNT; i++) {
            float x = mapX(Presets.FREQUENCIES[i], left, right);
            float y = mapY(gains[i], top, bottom);
            if (i == 0) {
                line.moveTo(x, y);
                area.moveTo(x, mapY(0f, top, bottom));
                area.lineTo(x, y);
            } else {
                line.lineTo(x, y);
                area.lineTo(x, y);
            }
        }
        area.lineTo(right, mapY(0f, top, bottom));
        area.close();
        canvas.drawPath(area, fill);
        canvas.drawPath(line, curve);

        float radius = 3.2f * density;
        for (int i = 0; i < Presets.BAND_COUNT; i++) {
            canvas.drawCircle(mapX(Presets.FREQUENCIES[i], left, right),
                    mapY(gains[i], top, bottom), radius, point);
        }
    }

    private float mapX(float frequency, float left, float right) {
        float min = (float) Math.log(32f);
        float max = (float) Math.log(16000f);
        float normalized = ((float) Math.log(frequency) - min) / (max - min);
        return left + normalized * (right - left);
    }

    private float mapY(float db, float top, float bottom) {
        float clamped = Math.max(-6f, Math.min(6f, db));
        return top + ((6f - clamped) / 12f) * (bottom - top);
    }
}
''', encoding="utf-8")

def replace_once(path: Path, old: str, new: str, label: str):
    source = path.read_text(encoding="utf-8")
    if old not in source:
        raise SystemExit("Patch anchor not found: " + label)
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# Correct preamp behaviour: only attenuate when the user profile contains a positive peak.
service = service_file.read_text(encoding="utf-8")
service = service.replace(
'''            float headroom = prefs.getFloat(MainActivity.KEY_HEADROOM, 4.5f);

            short bandCount = equalizer.getNumberOfBands();''',
'''            float headroom = prefs.getFloat(MainActivity.KEY_HEADROOM, 1.0f);
            if (headroom < 0f || headroom > 3f) {
                headroom = 1.0f; // migrate the former fixed 4.5 dB attenuation
                prefs.edit().putFloat(MainActivity.KEY_HEADROOM, headroom).apply();
            }
            float preampDb = Presets.getRequiredPreamp(gains, headroom);

            short bandCount = equalizer.getNumberOfBands();'''
)
service = service.replace(
'''                float gainDb = interpolateGain(centerHz, gains) - headroom;''',
'''                float gainDb = Presets.interpolateGain(centerHz, gains) - preampDb;'''
)
service = service.replace(
'''            saveStatus("Системный EQ включён · полос: " + changed + " · session 0", true);''',
'''            String preampText = String.format(java.util.Locale.US, "%.1f", preampDb).replace('.', ',');
            saveStatus("EQ включён · " + changed + " полос · Auto preamp: −" + preampText + " dB", true);'''
)
service = service.replace(
'''                .putString(MainActivity.KEY_STATUS, status)
                .putBoolean(MainActivity.KEY_ACTIVE, active)''',
'''                .putString(MainActivity.KEY_STATUS, status)
                .putBoolean(MainActivity.KEY_ACTIVE, active)'''
)
# Remove the now redundant private interpolation routine.
start = service.find('    private float interpolateGain(float frequency, float[] gains) {')
if start >= 0:
    end = service.find('    private void saveStatus(', start)
    if end < 0:
        raise SystemExit("Could not locate end of old interpolation method")
    service = service[:start] + service[end:]
service_file.write_text(service, encoding="utf-8")

# UI: persist the selected preset and use safety margin instead of a fixed global cut.
replace_once(main_file,
'''    static final String KEY_HEADROOM = "headroom_db";
    static final String KEY_ACTIVE''',
'''    static final String KEY_HEADROOM = "headroom_db";
    static final String KEY_PRESET = "selected_preset";
    static final String KEY_ACTIVE''', "preset preference key")

replace_once(main_file,
'''    private TextView headroomValue;
    private SeekBar headroomSeek;''',
'''    private TextView headroomValue;
    private TextView preampInfo;
    private TextView presetDescription;
    private EqCurveView curveView;
    private SeekBar headroomSeek;''', "UI fields")

replace_once(main_file,
'''    private void loadValues() {
        headroom = prefs.getFloat(KEY_HEADROOM, Presets.ALL[0].headroom);
        for (int i = 0; i < gains.length; i++) {
            gains[i] = prefs.getFloat(bandKey(i), Presets.ALL[0].gains[i]);
        }
    }''',
'''    private void loadValues() {
        boolean legacySettings = !prefs.contains(KEY_PRESET);
        boolean hasStoredBandValues = prefs.contains(bandKey(0));
        selectedPreset = legacySettings
                ? (hasStoredBandValues ? -1 : 0)
                : prefs.getInt(KEY_PRESET, 0);
        if (selectedPreset >= Presets.ALL.length) selectedPreset = 0;
        headroom = prefs.getFloat(KEY_HEADROOM, Presets.ALL[0].headroom);
        if (legacySettings || headroom < 0f || headroom > 3f) headroom = 1.0f;
        for (int i = 0; i < gains.length; i++) {
            gains[i] = prefs.getFloat(bandKey(i), Presets.ALL[0].gains[i]);
        }
        if (legacySettings) {
            prefs.edit().putInt(KEY_PRESET, selectedPreset).putFloat(KEY_HEADROOM, headroom).apply();
        }
    }''', "load values")

replace_once(main_file,
'''        SharedPreferences.Editor editor = prefs.edit().putFloat(KEY_HEADROOM, headroom);''',
'''        SharedPreferences.Editor editor = prefs.edit()
                .putInt(KEY_PRESET, selectedPreset)
                .putFloat(KEY_HEADROOM, headroom);''', "save selected preset")

replace_once(main_file,
'''        reset.setOnClickListener(v -> selectPreset(0));''',
'''        reset.setOnClickListener(v -> selectPreset(Presets.REFERENCE_INDEX));''', "reset to true reference")

replace_once(main_file,
'''        page.addView(presetScroll);
        buildPresetButtons();

        addSectionTitle(page, "10-ПОЛОСНЫЙ EQ", "Ручная настройка · шаг 0,5 dB");''',
'''        page.addView(presetScroll);
        buildPresetButtons();

        presetDescription = text("", 12, MUTED, false);
        presetDescription.setPadding(dp(2), dp(8), dp(2), 0);
        page.addView(presetDescription);

        addSectionTitle(page, "КРИВАЯ КОРРЕКЦИИ", "Это заданная коррекция EQ, не измеренная акустическая АЧХ комнаты");
        LinearLayout curveCard = card(page);
        curveView = new EqCurveView(this);
        curveView.setGains(gains);
        curveCard.addView(curveView, new LinearLayout.LayoutParams(-1, dp(158)));

        addSectionTitle(page, "10-ПОЛОСНЫЙ EQ", "Ручная настройка · шаг 0,5 dB");''', "insert response curve")

replace_once(main_file,
'''        addSectionTitle(page, "ЗАПАС ПО УРОВНЮ", "Снижает риск цифрового перегруза при подъёме баса и верхов");''',
'''        addSectionTitle(page, "ЗАПАС ПО УРОВНЮ", "Автоматический preamp компенсирует только положительный пик EQ");''', "headroom section")

replace_once(main_file,
'''        headroomLine.addView(text("Headroom", 14, TEXT, true), new LinearLayout.LayoutParams(0, -2, 1f));
        headroomValue = text(formatDb(-headroom), 14, ACCENT, true);
        headroomLine.addView(headroomValue);
        headroomSeek = new SeekBar(this);
        headroomSeek.setMax(18);''',
'''        headroomLine.addView(text("Safety margin", 14, TEXT, true), new LinearLayout.LayoutParams(0, -2, 1f));
        headroomValue = text(formatDb(headroom), 14, ACCENT, true);
        headroomLine.addView(headroomValue);
        headroomSeek = new SeekBar(this);
        headroomSeek.setMax(6);''', "safety margin slider")

replace_once(main_file,
'''                headroom = progress * 0.5f;
                headroomValue.setText(formatDb(-headroom));''',
'''                headroom = progress * 0.5f;
                headroomValue.setText(formatDb(headroom));
                updatePreampInfo();''', "safety margin progress")

replace_once(main_file,
'''        headroomCard.addView(headroomSeek, hsp);
        headroomSeek.setOnSeekBarChangeListener''',
'''        headroomCard.addView(headroomSeek, hsp);
        preampInfo = text("", 12, MUTED, false);
        LinearLayout.LayoutParams pip = matchWrap();
        pip.topMargin = dp(4);
        headroomCard.addView(preampInfo, pip);
        updatePreampInfo();
        headroomSeek.setOnSeekBarChangeListener''', "preamp note")

replace_once(main_file,
'''        TextView note = text("Важно: Android может запретить стороннему приложению обработку всего системного звука. Приложение покажет статус AudioEffect; если звук не меняется, это ограничение прошивки или аудиодрайвера, а не самого пресета.", 12, MUTED, false);''',
'''        TextView note = text("Профили — осторожные стартовые кривые, а не заводская калибровка: у HT-CT290 нет опубликованного измерения АЧХ в твоей комнате. Для музыки начни с режима MUSIC на саундбаре и нейтрального уровня сабвуфера. Сравнивай EQ on/off на одинаковой громкости. Android может ограничить системный эффект; session 0 официально считается устаревшим способом.", 12, MUTED, false);''', "honest audiophile note")

replace_once(main_file,
'''        setContentView(scroll);
        updateBandControls();''',
'''        setContentView(scroll);
        updateBandControls();
        updateCurve();
        refreshPresetDescription();
        updatePreampInfo();''', "initial UI refresh")

replace_once(main_file,
'''        headroomValue.setText(formatDb(-headroom));
        fillingUi = false;
        saveValues();
        buildPresetButtons();
        applyIfEnabled();''',
'''        headroomValue.setText(formatDb(headroom));
        fillingUi = false;
        saveValues();
        buildPresetButtons();
        refreshPresetDescription();
        updateCurve();
        updatePreampInfo();
        applyIfEnabled();''', "preset selection refresh")

replace_once(main_file,
'''                gains[bandIndex] = fromProgress(progress);
                bandValues[bandIndex].setText(formatDb(gains[bandIndex]));''',
'''                gains[bandIndex] = fromProgress(progress);
                bandValues[bandIndex].setText(formatDb(gains[bandIndex]));
                if (fromUser) {
                    selectedPreset = -1;
                    updateCurve();
                    updatePreampInfo();
                }''', "manual curve update")

replace_once(main_file,
'''                saveValues();
                applyIfEnabled();
            }
        });
        if (index != Presets.BAND_COUNT - 1)''',
'''                saveValues();
                buildPresetButtons();
                refreshPresetDescription();
                updateCurve();
                updatePreampInfo();
                applyIfEnabled();
            }
        });
        if (index != Presets.BAND_COUNT - 1)''', "manual slider save")

# Add presentation helpers before addBandControl.
replace_once(main_file,
'''    private void addBandControl(LinearLayout parent, int index) {''',
'''    private void updateCurve() {
        if (curveView != null) curveView.setGains(gains);
    }

    private void refreshPresetDescription() {
        if (presetDescription == null) return;
        if (selectedPreset >= 0 && selectedPreset < Presets.ALL.length) {
            Presets.Preset preset = Presets.ALL[selectedPreset];
            presetDescription.setText(preset.name + " — " + preset.subtitle);
        } else {
            presetDescription.setText("CUSTOM — пользовательская кривая. Изменения сохранены отдельно от пресетов.");
        }
    }

    private void updatePreampInfo() {
        if (preampInfo == null) return;
        float preamp = Presets.getRequiredPreamp(gains, headroom);
        preampInfo.setText(preamp > 0f
                ? "Auto preamp: " + formatDb(-preamp) + " · максимум EQ компенсирован для запаса"
                : "Auto preamp: 0,0 dB · подъёмов выше 0 dB нет");
    }

    private void addBandControl(LinearLayout parent, int index) {''', "add EQ helpers")

main_file.write_text(main_file.read_text(encoding="utf-8"), encoding="utf-8")

# Update package version.
build_file = project / "app/build.gradle"
build = build_file.read_text(encoding="utf-8")
build = build.replace("versionCode 1", "versionCode 2").replace("versionName '1.0.0'", "versionName '1.1.0'")
build_file.write_text(build, encoding="utf-8")
print("Audiophile tuning applied to", project)
