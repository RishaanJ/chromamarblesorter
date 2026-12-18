from vex import *
import urandom
import math      

brain=Brain()



wait(30, MSEC)


def initializeRandomSeed():
    wait(100, MSEC)
    random = brain.battery.voltage(MV) + brain.battery.current(CurrentUnits.AMP) * 100 + brain.timer.system_high_res()
    urandom.seed(int(random))
      
initializeRandomSeed()


def play_vexcode_sound(sound_name):
    print("VEXPlaySound:" + sound_name)
    wait(5, MSEC)

wait(200, MSEC)
print("\033[2J")

BATCH_SIZE = 12
AGITATE_EVERY = 2
AGITATE_REPEATS = 2
AGITATE_OFFSETS = (-50, 50, 0)
AGITATE_SPEED_PCT = 100
AGITATE_PAUSE_MS = 0
from vex import *
import math

brain = Brain()

optical = Optical(Ports.PORT1)
susan   = Motor(Ports.PORT2, GearSetting.RATIO_18_1, False)
spindexer = Motor(Ports.PORT11, GearSetting.RATIO_18_1, False)
kicker  = Servo(brain.three_wire_port.a)
line    = Line(brain.three_wire_port.b)
button  = Bumper(brain.three_wire_port.c)

KICK_REST_DEG   = -40
KICK_FIRE_DEG   = 40
KICK_HOLD_MS    = 350
SERVO_STEP_DEG  = 5

SUSAN_BOX_POSITIONS = [0.0, 159.6, 307.6, 459.6]
SUSAN_POS_FILE      = "susan_boxes_v4.csv"
LOAD_SUSAN_FROM_SD  = False
SUSAN_JOG_DEG       = 10
SUSAN_SPEED_PCT     = 30
SUSAN_TIMEOUT_S     = 3
CYCLE_USE_SUSAN     = True

SPINDEXER_ATTACHED = True
SPIN_GEAR_RATIO    = 1.0
SPIN_POCKETS       = 1
SPIN_SPEED_PCT     = 25
SPIN_TIMEOUT_S     = 4
SPIN_TOL_DEG       = 15
SPIN_NUDGE_DEG     = 5
FEED_LAND_MS       = 1200
FEED_MAX_TRIES     = 20

LAND_STABLE_READS  = 3
CLEAR_STABLE_READS = 2
QUICK_SAMPLES      = 3
SETTLE_MS          = 300

LIGHT_POWER  = 100
READ_SAMPLES = 10
READ_GAP_MS  = 20

LINE_TRIGGER_DELTA = 10
LINE_TIMEOUT_MS    = 2000

K = 3
EMPTY              = 0
NUM_TYPES          = 4
CLEAR              = 4
MARBLE_NAMES       = ("EMPTY", "Metal", "Wood", "White", "Clear")
SAMPLES_PER_MARBLE = 15
EMPTY_SAMPLES      = 15
TRAIN_FILE         = "chroma_train_v4_new.csv"
LOAD_TRAIN_FROM_SD = True

TRAIN = [
    (51.31, 1.52, 0),
    (51.31, 1.50, 0),
    (50.18, 1.50, 0),
    (46.35, 1.49, 0),
    (49.32, 1.45, 0),
    (47.82, 1.49, 0),
    (50.73, 9.89, 1),
    (50.60, 9.96, 1),
    (50.63, 9.91, 1),
    (51.09, 9.91, 1),
    (38.22, 9.57, 2),
    (38.12, 9.57, 2),
    (38.07, 9.57, 2),
    (38.07, 9.57, 2),
    (49.33, 25.59, 3),
    (49.43, 25.59, 3),
    (49.33, 25.59, 3),
    (49.33, 25.59, 3),
    (49.07, 5.23, 4),
    (48.83, 5.27, 4),
    (49.53, 5.28, 4),
    (49.27, 5.33, 4),
]

class Back(Exception):
    pass

HUE_SCALE = 1.0
BRIGHT_SCALE = 1.0
UNSURE_DIST = 1.0
line_baseline = 0.0
light_power = LIGHT_POWER
_button_was = False
spin_target = 0.0
spin_zeroed = False
PUSH = -2


def now():
    return brain.timer.time(MSEC)


def log(msg):
    print("[{:>7}] {}".format(int(now()), msg))


def name(t):
    return "EMPTY" if t == EMPTY else "T{} {}".format(t, MARBLE_NAMES[t])


def button_clicked():
    global _button_was
    p = button.pressing()
    clicked = p and not _button_was
    _button_was = p
    return clicked


def poll_tap():
    if not brain.screen.pressing():
        return None
    x = brain.screen.x_position()
    y = brain.screen.y_position()
    while brain.screen.pressing():
        wait(10, MSEC)
    return (x, y)


def check_back():
    if poll_tap():
        raise Back()


def sleep_ms(ms):
    t0 = now()
    while now() - t0 < ms:
        check_back()
        wait(10, MSEC)


ROW_H = 24


def clear():
    brain.screen.set_fill_color(Color.BLACK)
    brain.screen.clear_screen(Color.BLACK)
    brain.screen.set_font(FontType.MONO20)


def text(row, s, color=Color.WHITE):
    y = row * ROW_H
    brain.screen.set_pen_color(Color.BLACK)
    brain.screen.draw_rectangle(0, y - 19, 480, ROW_H, Color.BLACK)
    brain.screen.set_pen_color(color)
    brain.screen.set_fill_color(Color.BLACK)
    brain.screen.print_at(s, x=8, y=y)


def draw_button(x, y, w, h, label, color, ink=Color.WHITE):
    brain.screen.set_pen_color(Color.WHITE)
    brain.screen.draw_rectangle(x, y, w, h, color)
    brain.screen.set_pen_color(ink)
    brain.screen.set_fill_color(color)
    brain.screen.print_at(label, x=x + 8, y=y + h // 2 + 7)
    brain.screen.set_fill_color(Color.BLACK)
    brain.screen.set_pen_color(Color.WHITE)


def draw_grid(labels, cols, x0, y0, width, height, gap=8):
    rows = (len(labels) + cols - 1) // cols
    w = (width - gap * (cols + 1)) // cols
    h = (height - gap * (rows + 1)) // rows
    rects = []
    for i in range(len(labels)):
        r, c = i // cols, i % cols
        x = x0 + gap + c * (w + gap)
        y = y0 + gap + r * (h + gap)
        draw_button(x, y, w, h, labels[i], Color.BLUE)
        rects.append((x, y, w, h))
    return rects


def draw_buttons(labels):
    return draw_grid(labels, len(labels), 0, 162, 480, 78)


def hit(rects, x, y):
    for i in range(len(rects)):
        rx, ry, rw, rh = rects[i]
        if rx <= x <= rx + rw and ry <= y <= ry + rh:
            return i
    return -1


def poll_input(rects):
    if button_clicked():
        return PUSH
    t = poll_tap()
    if t:
        return hit(rects, t[0], t[1])
    return -1


def wait_input(rects):
    while True:
        i = poll_input(rects)
        if i != -1:
            return i
        wait(10, MSEC)


def fmt(v, spec="{:.0f}"):
    return "-" if v is None else spec.format(v)


def set_light(power):
    global light_power
    light_power = max(0, min(100, power))
    if light_power == 0:
        optical.set_light(LedStateType.OFF)
    else:
        optical.set_light(LedStateType.ON)
        optical.set_light_power(light_power, PERCENT)


def setup_hardware():
    kicker.set_position(KICK_REST_DEG, DEGREES)
    set_light(LIGHT_POWER)
    susan.set_velocity(SUSAN_SPEED_PCT, PERCENT)
    susan.set_timeout(SUSAN_TIMEOUT_S, SECONDS)
    susan.stop(COAST)
    spindexer.set_velocity(SPIN_SPEED_PCT, PERCENT)
    spindexer.set_timeout(SPIN_TIMEOUT_S, SECONDS)
    spindexer.stop(COAST)


def read_optical(n=READ_SAMPLES):
    sx = 0.0
    sy = 0.0
    bsum = 0.0
    for i in range(n):
        r = optical.hue() * math.pi / 180.0
        sx += math.cos(r)
        sy += math.sin(r)
        bsum += optical.brightness()
        wait(READ_GAP_MS, MSEC)
    hue = (math.atan2(sy, sx) * 180.0 / math.pi) % 360
    return hue, bsum / n


def calibrate_line():
    global line_baseline
    total = 0.0
    for i in range(20):
        total += line.reflectivity(PERCENT)
        wait(10, MSEC)
    line_baseline = total / 20.0
    log("Line baseline = {:.1f}%".format(line_baseline))


def line_delta():
    return abs(line.reflectivity(PERCENT) - line_baseline)


def kick():
    kicker.set_position(KICK_FIRE_DEG, DEGREES)
    wait(KICK_HOLD_MS, MSEC)
    kicker.set_position(KICK_REST_DEG, DEGREES)


def kick_and_confirm():
    for attempt in range(2):
        kicker.set_position(KICK_FIRE_DEG, DEGREES)
        t0 = now()
        retracted = False
        seen = False
        while now() - t0 < LINE_TIMEOUT_MS:
            if not retracted and now() - t0 >= KICK_HOLD_MS:
                kicker.set_position(KICK_REST_DEG, DEGREES)
                retracted = True
            if line_delta() >= LINE_TRIGGER_DELTA:
                seen = True
            if seen and retracted:
                break
            wait(5, MSEC)
        if not retracted:
            kicker.set_position(KICK_REST_DEG, DEGREES)
        if seen:
            return True
        log("Line tracker never saw the marble, kick retry")
        wait(300, MSEC)
    return False


def susan_to(deg):
    susan.spin_to_position(deg, DEGREES, SUSAN_SPEED_PCT, PERCENT, True)
    susan.stop(HOLD)


def susan_to_type(t):
    if 1 <= t <= NUM_TYPES:
        susan_to(SUSAN_BOX_POSITIONS[t - 1])


def save_susan_positions_sd():
    try:
        if not brain.sdcard.is_inserted():
            log("No SD card: Susan positions kept only until restart")
            return False
        data = "".join(["{:.1f}\n".format(p) for p in SUSAN_BOX_POSITIONS])
        brain.sdcard.savefile(SUSAN_POS_FILE, bytearray(data, "utf-8"))
        log("Susan positions saved to SD as " + SUSAN_POS_FILE)
        return True
    except Exception as e:
        log("Susan position save failed: " + str(e))
        return False


def load_susan_positions_sd():
    global SUSAN_BOX_POSITIONS
    try:
        if not brain.sdcard.is_inserted() or not brain.sdcard.exists(SUSAN_POS_FILE):
            return False
        raw = bytes(brain.sdcard.loadfile(SUSAN_POS_FILE)).decode("utf-8")
        positions = [float(line) for line in raw.splitlines() if line.strip()]
        if len(positions) != NUM_TYPES or abs(positions[0]) > 0.01:
            log("Susan position file invalid; using built-in positions")
            return False
        SUSAN_BOX_POSITIONS = positions
        log("Loaded Susan positions from SD: " + str(SUSAN_BOX_POSITIONS))
        return True
    except Exception as e:
        log("Susan position load failed; using built-in positions: " + str(e))
        return False


def hue_diff(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def _std(vals):
    if not vals:
        return 1.0
    m = sum(vals) / len(vals)
    s = math.sqrt(sum([(v - m) ** 2 for v in vals]) / len(vals))
    return s if s > 0.001 else 1.0


def feat_dist(h1, b1, h2, b2):
    dh = hue_diff(h1, h2) / HUE_SCALE
    db = (b1 - b2) / BRIGHT_SCALE
    return math.sqrt(dh * dh + db * db)


def has_empty():
    for p in TRAIN:
        if p[2] == EMPTY:
            return True
    return False


def count_of(t):
    return len([p for p in TRAIN if p[2] == t])


def prepare_model():
    global HUE_SCALE, BRIGHT_SCALE, UNSURE_DIST
    marbles = [p for p in TRAIN if p[2] != EMPTY] or TRAIN
    HUE_SCALE = _std([p[0] for p in marbles])
    BRIGHT_SCALE = _std([p[1] for p in marbles])
    closest_other = 1e9
    for a in TRAIN:
        for b in TRAIN:
            if a[2] != b[2]:
                d = feat_dist(a[0], a[1], b[0], b[1])
                if d < closest_other:
                    closest_other = d
    UNSURE_DIST = closest_other / 2.0 if closest_other < 1e9 else 1.0
    log("Model ready: {} samples ({} EMPTY), hue_scale={:.2f} bright_scale={:.2f} unsure>{:.2f}".format(
        len(TRAIN), count_of(EMPTY), HUE_SCALE, BRIGHT_SCALE, UNSURE_DIST))
    if not has_empty():
        log("WARNING: no EMPTY samples - run KNN Trn -> EMPTY so marbles can be detected")


def knn_classify(h, b, data=None):
    if data is None:
        data = TRAIN
    empty_b = [p[1] for p in data if p[2] == EMPTY]
    occupied = [p for p in data if p[2] != EMPTY]
    if empty_b and occupied:
        ceiling = max(empty_b)
        floor = min(p[1] for p in occupied)
        if ceiling < floor:
            if b <= (ceiling + floor) / 2.0:
                gap = min(abs(b - v) for v in empty_b) / BRIGHT_SCALE
                return EMPTY, gap, gap > UNSURE_DIST
            data = occupied
    dists = sorted([(feat_dist(h, b, p[0], p[1]), p[2]) for p in data],
                   key=lambda t: t[0])
    top = dists[:K]
    votes = {}
    for d, c in top:
        votes[c] = votes.get(c, 0) + 1
    best = max(votes.values())
    label = top[0][1]
    for d, c in top:
        if votes[c] == best:
            label = c
            break
    nearest = top[0][0]
    unsure = nearest > UNSURE_DIST or best < 2
    return label, nearest, unsure


def self_check():
    res = {}
    for i in range(len(TRAIN)):
        rest = TRAIN[:i] + TRAIN[i + 1:]
        t = TRAIN[i][2]
        label, d, u = knn_classify(TRAIN[i][0], TRAIN[i][1], rest)
        r, n = res.get(t, (0, 0))
        res[t] = (r + (1 if label == t else 0), n + 1)
        if label != t:
            log("self-check: sample {} ({}) read as {}".format(i, name(t), name(label)))
    return res


def self_check_total(res):
    r = sum([v[0] for v in res.values()])
    n = sum([v[1] for v in res.values()])
    return r, n


def classify_now(n=QUICK_SAMPLES):
    h, b = read_optical(n)
    label, d, unsure = knn_classify(h, b)
    return h, b, label, d, unsure


def wait_marble(allow_button=False):
    hits = 0
    while True:
        check_back()
        if allow_button and button_clicked():
            return True
        label = classify_now()[2]
        if label != EMPTY:
            hits += 1
            if hits >= LAND_STABLE_READS:
                return False
        else:
            hits = 0


def wait_clear(timeout_ms):
    t0 = now()
    hits = 0
    while now() - t0 < timeout_ms:
        check_back()
        if classify_now()[2] == EMPTY:
            hits += 1
            if hits >= CLEAR_STABLE_READS:
                return True
        else:
            hits = 0
    return False


def save_train_sd(rows):
    try:
        if not brain.sdcard.is_inserted():
            log("No SD card: TRAIN not saved")
            return False
        s = "".join(["{:.2f},{:.2f},{}\n".format(h, b, m) for h, b, m in rows])
        brain.sdcard.savefile(TRAIN_FILE, bytearray(s, "utf-8"))
        log("TRAIN saved to SD as " + TRAIN_FILE)
        return True
    except Exception as e:
        log("SD save failed: " + str(e))
        return False


def load_train_sd():
    global TRAIN
    try:
        if not LOAD_TRAIN_FROM_SD or not brain.sdcard.is_inserted():
            return False
        if not brain.sdcard.exists(TRAIN_FILE):
            return False
        raw = bytes(brain.sdcard.loadfile(TRAIN_FILE)).decode("utf-8")
        rows = []
        for ln in raw.split("\n"):
            parts = ln.strip().split(",")
            if len(parts) == 3:
                rows.append((float(parts[0]), float(parts[1]), int(parts[2])))
        if len(rows) >= K:
            TRAIN = rows
            log("Loaded {} samples from SD ({})".format(len(rows), TRAIN_FILE))
            return True
    except Exception as e:
        log("SD load failed, using TRAIN in the code: " + str(e))
    return False


def spin_move(target, speed_pct=SPIN_SPEED_PCT):
    spindexer.spin_to_position(target, DEGREES, speed_pct, PERCENT, True)
    return abs(spindexer.position(DEGREES) - target) <= SPIN_TOL_DEG


def index_one():
    global spin_target, spin_zeroed
    step = 360.0 / SPIN_POCKETS * SPIN_GEAR_RATIO
    spin_target += step
    if spin_move(spin_target):
        spindexer.stop(HOLD)
        return None
    log("Spindexer stalled at {:.0f} (target {:.0f}), retrying".format(
        spindexer.position(DEGREES), spin_target))
    spin_move(spin_target - step * 0.25)
    if spin_move(spin_target):
        spindexer.stop(HOLD)
        return None
    spindexer.stop(COAST)
    spin_zeroed = False
    log("Spindexer JAM")
    return "Spindexer JAM - clear it, re-home"


def wait_marble_for(timeout_ms):
    t0 = now()
    hits = 0
    while now() - t0 < timeout_ms:
        check_back()
        if classify_now()[2] != EMPTY:
            hits += 1
            if hits >= LAND_STABLE_READS:
                return True
        else:
            hits = 0
    return False


def agitate():
    global spin_zeroed
    spin_zeroed = False
    for offset in AGITATE_OFFSETS * AGITATE_REPEATS:
        check_back()
        if not spin_move(spin_target + offset * SPIN_GEAR_RATIO, AGITATE_SPEED_PCT):
            spindexer.stop(COAST)
            return "Agitation stalled - re-home"
        spindexer.stop(HOLD)
        if AGITATE_PAUSE_MS > 0:
            sleep_ms(AGITATE_PAUSE_MS)
    spin_zeroed = True
    return None


def feed(row=None):
    if not has_empty():
        return "No EMPTY samples - train EMPTY first"
    if not spin_zeroed:
        return "Spindexer not homed (test 9)"
    tries = 0
    while FEED_MAX_TRIES == 0 or tries < FEED_MAX_TRIES:
        tries += 1
        if row:
            text(row, "Feeding... try {}".format(tries), Color.YELLOW)
        err = index_one()
        if err:
            return err
        if wait_marble_for(FEED_LAND_MS):
            log("Feed: marble landed on try {}".format(tries))
            return None
        if tries % AGITATE_EVERY == 0 and (not FEED_MAX_TRIES or tries < FEED_MAX_TRIES):
            if row:
                text(row, "Agitating after {} misses".format(tries), Color.YELLOW)
            err = agitate()
            if err:
                return err
            if wait_marble_for(FEED_LAND_MS):
                log("Marble landed during agitation")
                return None
    log("Feed: nothing after {} tries".format(tries))
    return "No marble after {} tries (hopper empty?)".format(tries)


def home_spindexer():
    global spin_target, spin_zeroed
    clear()
    text(1, "SPINDEXER HOME  (port 11)", Color.YELLOW)
    text(2, "Line the pocket up under the")
    text(3, "funnel (pickup), then SET HOME")
    text(4, "< > nudge {} deg".format(SPIN_NUDGE_DEG))
    rects = draw_buttons(["<", ">", "SET HOME", "BACK"])
    while True:
        i = wait_input(rects)
        if i == 0 or i == 1:
            spindexer.spin_for(FORWARD, (SPIN_NUDGE_DEG if i == 1 else -SPIN_NUDGE_DEG) * SPIN_GEAR_RATIO,
                               DEGREES, SPIN_SPEED_PCT, PERCENT, True)
            spindexer.stop(HOLD)
        elif i == 2:
            spindexer.set_position(0, DEGREES)
            spindexer.stop(HOLD)
            spin_target = 0.0
            spin_zeroed = True
            log("Spindexer homed")
            return True
        elif i == 3:
            return False


def feed_for_test(row=None):
    if not SPINDEXER_ATTACHED:
        return "Spindexer off (SPINDEXER_ATTACHED)"
    if not spin_zeroed and not home_spindexer():
        return "Spindexer not homed"
    if classify_now()[2] != EMPTY:
        return "Cart already has a marble"
    return feed(row) or "Marble landed"


def print_train():
    print("")
    print("# ---- paste this over TRAIN in the code ----")
    print("TRAIN = [")
    for h, b, m in sorted(TRAIN, key=lambda p: p[2]):
        print("    ({:.1f}, {:.1f}, {}),".format(h, b, m))
    print("]")


def test_optical():
    clear()
    text(1, "1 OPTICAL  (port 1)", Color.YELLOW)
    rects = draw_buttons(["LED-", "LED+", "BACK"])
    text(6, "Button = log reading to console")
    t_draw = 0
    while True:
        i = poll_input(rects)
        if i == 2:
            set_light(LIGHT_POWER)
            return
        if i == 0 or i == 1:
            set_light(light_power + (10 if i == 1 else -10))
        h, b, label, d, unsure = classify_now()
        if i == PUSH:
            log("optical: hue {:.1f} bright {:.1f} LED {}% -> {} d={:.2f}".format(
                h, b, light_power, name(label), d))
        if now() - t_draw > 150:
            text(2, "Hue {:6.1f}   Bright {:5.1f}".format(h, b))
            text(3, "LED {}%  (train/run at {}%)".format(light_power, LIGHT_POWER),
                 Color.WHITE if light_power == LIGHT_POWER else Color.YELLOW)
            col = Color.WHITE if label == EMPTY else (Color.YELLOW if unsure else Color.GREEN)
            text(4, "KNN: {}  {}".format(name(label), "UNSURE" if unsure else ""), col)
            text(5, "dist {:.2f}  (limit {:.2f})".format(d, UNSURE_DIST))
            t_draw = now()


def test_line():
    clear()
    text(1, "2 LINE TRACKER  (3-wire B)", Color.YELLOW)
    text(2, "Keep the chute empty: calibrating")
    calibrate_line()
    text(2, "Roll marbles down. Button=recal")
    text(8, "Tap screen to go back")
    count = 0
    was = False
    pass_peak = 0.0
    weakest = None
    t_draw = 0
    while True:
        if poll_tap():
            return
        if button_clicked():
            text(2, "Keep the chute empty: calibrating")
            calibrate_line()
            text(2, "Roll marbles down. Button=recal")
            count, was, pass_peak, weakest = 0, False, 0.0, None
        dl = line_delta()
        trig = dl >= LINE_TRIGGER_DELTA
        if trig:
            pass_peak = max(pass_peak, dl)
        if trig and not was:
            count += 1
        if was and not trig:
            weakest = pass_peak if weakest is None else min(weakest, pass_peak)
            log("Line marble #{}  peak change {:.1f}".format(count, pass_peak))
            pass_peak = 0.0
        was = trig
        if now() - t_draw > 100:
            text(3, "Baseline {:.1f}%  trigger +/-{}".format(line_baseline, LINE_TRIGGER_DELTA))
            text(4, "Reflectivity: {:5.1f}%".format(line.reflectivity(PERCENT)))
            text(5, "Marbles seen: {}".format(count), Color.GREEN if trig else Color.WHITE)
            if weakest is not None:
                text(6, "Weakest marble change: {:.1f}".format(weakest))
                text(7, "Suggested LINE_TRIGGER_DELTA {:.0f}".format(max(3, weakest / 2)), Color.YELLOW)
            t_draw = now()
        wait(5, MSEC)


def clamp_servo(v):
    return max(-50, min(50, v))


def test_servo():
    global KICK_REST_DEG, KICK_FIRE_DEG
    clear()
    text(1, "3 SERVO KICKER  (3-wire A)", Color.YELLOW)
    text(4, "Push button = KICK")
    text(5, "R-/R+ rest, F-/F+ fire (5 deg)")
    rects = draw_buttons(["R-", "R+", "F-", "F+", "BACK"])
    kicker.set_position(KICK_REST_DEG, DEGREES)
    kicks = 0
    while True:
        text(2, "Rest {} deg   Fire {} deg".format(KICK_REST_DEG, KICK_FIRE_DEG))
        text(3, "Kicks: {}".format(kicks), Color.GREEN)
        i = wait_input(rects)
        if i == PUSH:
            kick()
            kicks += 1
        elif i == 0 or i == 1:
            KICK_REST_DEG = clamp_servo(KICK_REST_DEG + (SERVO_STEP_DEG if i == 1 else -SERVO_STEP_DEG))
            kicker.set_position(KICK_REST_DEG, DEGREES)
        elif i == 2 or i == 3:
            KICK_FIRE_DEG = clamp_servo(KICK_FIRE_DEG + (SERVO_STEP_DEG if i == 3 else -SERVO_STEP_DEG))
            kicker.set_position(KICK_FIRE_DEG, DEGREES)
            wait(500, MSEC)
            kicker.set_position(KICK_REST_DEG, DEGREES)
        elif i == 4:
            kicker.set_position(KICK_REST_DEG, DEGREES)
            print("KICK_REST_DEG   = {}".format(KICK_REST_DEG))
            print("KICK_FIRE_DEG   = {}".format(KICK_FIRE_DEG))
            return


def test_susan():
    global SUSAN_BOX_POSITIONS
    clear()
    rects = draw_grid(["BOX-", "BOX+", "SET BOX", "NUDGE-", "NUDGE+", "BACK"],
                      3, 0, 130, 480, 110, gap=6)
    slot = 0
    while True:
        text(1, "4 SUSAN  Here {:.0f}  Push=next".format(susan.position(DEGREES)), Color.YELLOW)
        for box in range(NUM_TYPES):
            text(box + 2, "{} Box {} {}: {:.1f} deg".format(
                ">" if box == slot else " ", box + 1,
                MARBLE_NAMES[box + 1], SUSAN_BOX_POSITIONS[box]))
        i = wait_input(rects)
        if i == PUSH or i == 0 or i == 1:
            slot = (slot + (-1 if i == 0 else 1)) % NUM_TYPES
            susan_to(SUSAN_BOX_POSITIONS[slot])
        elif i == 3 or i == 4:
            susan.spin_for(FORWARD, SUSAN_JOG_DEG if i == 4 else -SUSAN_JOG_DEG,
                           DEGREES, SUSAN_SPEED_PCT, PERCENT, True)
            susan.stop(HOLD)
        elif i == 2:
            here = susan.position(DEGREES)
            if slot == 0:
                susan.set_position(0, DEGREES)
                SUSAN_BOX_POSITIONS[0] = 0.0
            else:
                SUSAN_BOX_POSITIONS[slot] = here
            saved = save_susan_positions_sd()
            print("SUSAN_BOX_POSITIONS = {}".format(SUSAN_BOX_POSITIONS))
            log("Box {} position saved to {}".format(slot + 1, "SD" if saved else "RAM"))
        elif i == 5:
            print("SUSAN_BOX_POSITIONS = {}".format(SUSAN_BOX_POSITIONS))
            susan.stop(COAST)
            return


def collect(classes):
    plan = []
    for m in classes:
        n = EMPTY_SAMPLES if m == EMPTY else SAMPLES_PER_MARBLE
        for s in range(1, n + 1):
            plan.append((m, s, n))
    rows = []
    note = ""
    while len(rows) < len(plan):
        m, s, n = plan[len(rows)]
        clear()
        text(1, "5 KNN TRAIN  ({}/{})".format(len(rows) + 1, len(plan)), Color.YELLOW)
        if m == EMPTY:
            text(2, "Leave the cart EMPTY (no marble)", Color.GREEN)
            text(3, "Sample {} of {}  (nudge the cart)".format(s, n))
        else:
            text(2, "Put {} in the cart".format(name(m)))
            text(3, "Sample {} of {}  (turn it each time)".format(s, n))
        text(4, "SCAN or push button to read")
        if rows:
            h, b, lm = rows[-1]
            text(5, "Last: {}  hue {:.1f}  bright {:.1f}".format(name(lm), h, b))
        if note:
            text(6, note, Color.GREEN if note == "Marble landed" else Color.RED)
        can_feed = SPINDEXER_ATTACHED and m != EMPTY
        labels = (["FEED"] if can_feed else []) + ["SCAN", "UNDO", "BACK"]
        rects = draw_buttons(labels)
        i = wait_input(rects)
        note = ""
        if i == -1:
            continue
        act = "SCAN" if i == PUSH else labels[i]
        if act == "BACK":
            return None
        if act == "UNDO":
            if rows:
                rows.pop()
            continue
        if act == "FEED":
            text(4, "Feeding...", Color.YELLOW)
            note = feed_for_test(4)
            continue
        text(4, "Reading...", Color.YELLOW)
        h, b = read_optical(READ_SAMPLES)
        rows.append((h, b, m))
        log("{} sample {}: hue {:.1f} bright {:.1f}".format(name(m), s, h, b))
    return rows


def test_knn_train():
    global TRAIN
    clear()
    text(1, "5 KNN TRAIN - what to train?", Color.YELLOW)
    labels = ["ALL", "EMPTY"] + [name(t) for t in range(1, NUM_TYPES + 1)] + ["BACK"]
    rects = draw_grid(labels, 4, 0, 30, 480, 210)
    i = -1
    while i < 0:
        i = wait_input(rects)
    if i == len(labels) - 1:
        return
    if i == 0:
        classes = [EMPTY] + list(range(1, NUM_TYPES + 1))
    else:
        classes = [i - 1]

    rows = collect(classes)
    if rows is None:
        log("Training cancelled, nothing changed")
        return

    if i == 0:
        TRAIN = rows
    else:
        TRAIN = [p for p in TRAIN if p[2] != classes[0]] + rows
    print_train()
    prepare_model()
    right, total = self_check_total(self_check())
    saved = save_train_sd(TRAIN)
    clear()
    text(1, "TRAINING DONE", Color.GREEN)
    text(2, "Self-check: {}/{} correct".format(right, total),
         Color.GREEN if right == total else Color.YELLOW)
    text(3, "Saved to SD card" if saved else "Not saved (no SD card)")
    text(4, "TRAIN is also in the console.")
    if not has_empty():
        text(5, "No EMPTY samples yet - train EMPTY!", Color.RED)
    draw_buttons(["OK"])
    wait_input([(0, 0, 480, 240)])


def verified_read():
    for attempt in range(2):
        votes = {}
        for i in range(3):
            check_back()
            reading = classify_now(READ_SAMPLES)
            label = reading[2]
            if not reading[4]:
                votes.setdefault(label, []).append(reading)
        for group in votes.values():
            if len(group) >= 2:
                return group[-1]
        if attempt == 0:
            text(2, "Uncertain - rescanning", Color.YELLOW)
            sleep_ms(SETTLE_MS)
    return None


def show_reading(h, b, label, d, unsure, row=3):
    text(row, "hue {:.1f}  bright {:.1f}".format(h, b))
    text(row + 1, name(label), Color.YELLOW if unsure else Color.GREEN)
    text(row + 2, "dist {:.2f} (limit {:.2f}) {}".format(
        d, UNSURE_DIST, "UNSURE" if unsure else "sure"))


def test_knn_classify():
    clear()
    text(1, "6 KNN TEST", Color.YELLOW)
    auto = has_empty()
    if auto:
        text(2, "Drop a marble in (button=read now)")
    else:
        text(2, "No EMPTY data: button = read", Color.RED)
    text(8, "Tap screen to go back")
    tally = [0] * (NUM_TYPES + 1)
    while True:
        text(7, "Waiting for a marble..." if auto else "Press button to read")
        if auto:
            forced = wait_marble(allow_button=True)
            if not forced:
                sleep_ms(SETTLE_MS)
        else:
            while not button_clicked():
                check_back()
                wait(10, MSEC)
        reading = verified_read()
        while reading is None:
            text(2, "Uncertain - paused", Color.YELLOW)
            text(3, "Button to rescan, tap to exit")
            while not button_clicked():
                check_back()
                wait(20, MSEC)
            reading = verified_read()
        text(2, "Verified")
        h, b, label, d, unsure = reading
        show_reading(h, b, label, d, unsure)
        if 0 <= label <= NUM_TYPES:
            tally[label] += 1
        text(6, "E{} M{} W{} Wh{} C{}".format(
            tally[0], tally[1], tally[2], tally[3], tally[4]))
        log("KNN: hue {:.1f} bright {:.1f} -> {} (d={:.2f}{})".format(
            h, b, name(label), d, " UNSURE" if unsure else ""))
        if auto and label != EMPTY:
            text(7, "Remove the marble...")
            while not wait_clear(1000):
                pass


def test_model():
    clear()
    text(1, "7 MODEL   (button = print TRAIN)", Color.YELLOW)
    res = self_check()
    for t in range(0, NUM_TYPES + 1):
        r, n = res.get(t, (0, 0))
        if n == 0:
            text(t + 2, "{:<6} no samples".format(name(t)), Color.RED)
        else:
            text(t + 2, "{:<6} {:>2} samples  self-check {}/{}".format(name(t), n, r, n),
                 Color.GREEN if r == n else Color.YELLOW)
    right, total = self_check_total(res)
    text(NUM_TYPES + 3, "Total {}/{}  unsure > {:.2f}  K={}".format(right, total, UNSURE_DIST, K))
    text(NUM_TYPES + 4, "Tap screen to go back")
    while True:
        if poll_tap():
            return
        if button_clicked():
            print_train()
            log("Self-check {}/{}".format(right, total))
        wait(20, MSEC)


def celebrate(tally, ok, inferred, missed):
    clear()
    text(4, "          BATCH COMPLETE!", Color.YELLOW)
    text(5, "           {} / {} SORTED".format(ok + inferred, BATCH_SIZE), Color.GREEN)
    text(6, "       M{}  W{}  Wh{}  C{}".format(*tally[1:5]))
    text(7, "Line {}   Clear est. {}   Miss {}".format(ok, inferred, missed))
    text(8, "          Tap to return")
    colors = (Color.YELLOW, Color.BLUE, Color.GREEN, Color.WHITE, Color.RED)
    screen = brain.screen
    for frame in range(42):
        for band in (0, 202):
            screen.set_pen_color(Color.BLACK)
            screen.draw_rectangle(0, band, 480, 36, Color.BLACK)
            for n in range(24):
                c = colors[(n + band) % len(colors)]
                screen.set_pen_color(c)
                x = (n * 73 + frame * (n % 5 - 2)) % 471
                y = band + (n * 13 + frame * (2 + n % 4)) % 29
                screen.draw_rectangle(x, y, 7, 5, c)
        sleep_ms(70)
    while not poll_tap():
        wait(20, MSEC)


def test_cycle():
    clear()
    text(1, "8 CYCLE   (tap = back)", Color.YELLOW)
    if not has_empty():
        text(2, "No EMPTY samples: can't detect", Color.RED)
        text(3, "marbles. Run KNN Trn -> EMPTY.", Color.RED)
        text(8, "Tap screen to go back")
        while not poll_tap():
            wait(20, MSEC)
        return
    if SPINDEXER_ATTACHED and not spin_zeroed:
        if not home_spindexer():
            return
        clear()
        text(1, "8 CYCLE   (tap = back)", Color.YELLOW)
    text(2, "Keep the chute empty: calibrating")
    kicker.set_position(KICK_REST_DEG, DEGREES)
    calibrate_line()
    tally = [0] * (NUM_TYPES + 1)
    ok = 0
    missed = 0
    clear_unconfirmed = 0
    text(7, "Sorted 0/{}".format(BATCH_SIZE), Color.GREEN)
    try:
        while True:
            if SPINDEXER_ATTACHED:
                if classify_now()[2] == EMPTY:
                    text(2, "Status: feeding")
                    err = feed(2)
                    if err:
                        text(2, err, Color.RED)
                        text(8, "Tap screen to go back")
                        log("cycle: " + err)
                        while True:
                            check_back()
                            wait(20, MSEC)
            else:
                text(2, "Status: drop a marble in the cart")
                wait_marble()
            text(2, "Status: reading")
            sleep_ms(SETTLE_MS)
            reading = verified_read()
            while reading is None:
                text(2, "Uncertain - paused", Color.YELLOW)
                text(3, "Button to rescan, tap to exit")
                while not button_clicked():
                    check_back()
                    wait(20, MSEC)
                reading = verified_read()
            text(2, "Verified")
            h, b, label, d, unsure = reading
            show_reading(h, b, label, d, unsure)
            if label == EMPTY:
                log("cycle: false trigger (settled read is EMPTY)")
                continue
            if CYCLE_USE_SUSAN:
                text(2, "Status: turning to {}".format(name(label)))
                susan_to_type(label)
            text(2, "Status: kicking")
            if label == CLEAR:
                kick()
                confirmed = False
            else:
                confirmed = kick_and_confirm()
            if not wait_clear(1000):
                text(2, "Cart not clear - paused", Color.RED)
                text(8, "Tap to exit. Check cart.")
                while True:
                    check_back()
                    wait(20, MSEC)
            if label == CLEAR:
                clear_unconfirmed += 1
                tally[label] += 1
            elif confirmed:
                ok += 1
                tally[label] += 1
            else:
                missed += 1
                text(2, "Chute miss - not counted", Color.RED)
                sleep_ms(800)
            total = ok + clear_unconfirmed
            text(6, "M{} W{} Wh{} C{}".format(*tally[1:5]))
            text(7, "Sorted {}/{}  Clear est. {}  Miss {}".format(
                total, BATCH_SIZE, clear_unconfirmed, missed), Color.GREEN)
            log("Sorted {}/{} | {} | line {} | misses {}".format(
                total, BATCH_SIZE, name(label), confirmed, missed))
            if total >= BATCH_SIZE:
                susan.stop(COAST)
                spindexer.stop(HOLD)
                celebrate(tally, ok, clear_unconfirmed, missed)
                return
    except Back:
        kicker.set_position(KICK_REST_DEG, DEGREES)
        susan.stop(COAST)
        spindexer.stop(HOLD)
        log("Cycle stopped: {} line-confirmed, {} clear unconfirmed, {} missed".format(
            ok, clear_unconfirmed, missed))


def test_spindexer():
    if not spin_zeroed and not home_spindexer():
        return
    steps = 0
    msg = ""
    while True:
        clear()
        text(1, "9 SPINDEXER  (port 11)", Color.YELLOW)
        text(2, "Push button / STEP = one pocket")
        text(3, "Steps {}   pos {:.0f} / target {:.0f}".format(
            steps, spindexer.position(DEGREES), spin_target))
        text(4, "Speed {}%  ratio {}  pockets {}".format(SPIN_SPEED_PCT, SPIN_GEAR_RATIO, SPIN_POCKETS))
        if msg:
            text(5, msg, Color.GREEN if msg in ("OK", "Marble landed") else Color.RED)
        rects = draw_buttons(["STEP", "FEED", "HOME", "BACK"])
        i = wait_input(rects)
        if i == PUSH or i == 0:
            text(5, "Stepping...", Color.YELLOW)
            err = index_one()
            msg = err or "OK"
            if not err:
                steps += 1
        elif i == 1:
            text(5, "Feeding...", Color.YELLOW)
            msg = feed_for_test(5)
        elif i == 2:
            home_spindexer()
            msg = "Homed" if spin_zeroed else "Not homed"
        elif i == 3:
            return


MENU = [
    ("1 Optical", test_optical),
    ("2 Line",    test_line),
    ("3 Servo",   test_servo),
    ("4 Susan",   test_susan),
    ("5 KNN Trn", test_knn_train),
    ("6 KNN Tst", test_knn_classify),
    ("7 Model",   test_model),
    ("8 Cycle",   test_cycle),
    ("9 Spindex", test_spindexer),
]


def draw_menu():
    clear()
    return draw_grid([m[0] for m in MENU], 4, 0, 0, 480, 240)


def main():
    setup_hardware()
    if LOAD_SUSAN_FROM_SD:
        load_susan_positions_sd()
    load_train_sd()
    prepare_model()
    right, total = self_check_total(self_check())
    log("Self-check on TRAIN: {}/{} correct".format(right, total))
    while True:
        rects = draw_menu()
        i = -1
        while i < 0:
            t = poll_tap()
            if t:
                i = hit(rects, t[0], t[1])
            wait(10, MSEC)
        log("Menu -> " + MENU[i][0])
        try:
            MENU[i][1]()
        except Back:
            pass
        kicker.set_position(KICK_REST_DEG, DEGREES)
        set_light(LIGHT_POWER)


main()
