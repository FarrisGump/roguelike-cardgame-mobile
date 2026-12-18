shader_type canvas_item;
// Orientation flip: the screen only rotates into place (no scaling, no other motion),
// turning the same way the phone turned, and black pixel smoke trails off the phone's
// bottom edge. The smoke is attached to the rotating screen and turns with it,
// streaming along that edge the opposite way to the turn. progress runs past 1 so the
// last smoke can clear after the turn ends.
// progress 0 = still turned sideways, 1 = settled. dir +1 = turns clockwise on screen.
// The smoke is snapped to the game's 6px pixel grid; the screen keeps full resolution.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float dir = 1.0;
uniform float pixel = 6.0;
uniform vec4 void_col : source_color = vec4(0.106, 0.09, 0.2, 1.0);     // #1b1733
uniform vec4 ink : source_color = vec4(0.02, 0.016, 0.04, 1.0);         // #05040a
uniform vec4 smoke : source_color = vec4(0.051, 0.047, 0.118, 1.0);     // #0d0c1e
uniform vec4 rim_light : source_color = vec4(0.235, 0.227, 0.424, 1.0); // #3c3a6c

const float HALF_PI = 1.5707963;
const int STEPS = 40;        // smoke puffs sampled along each tail
const float SPAN = 0.55;     // how long smoke lives (progress units)
const float FLOW = 1100.0;   // px per turn the smoke streams along the edge
const float SPREAD = 700.0;  // px per turn it drifts in from the edge

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0; float a = 0.5;
	for (int i = 0; i < 3; i++) { v += noise(p) * a; p *= 2.03; a *= 0.5; }
	return v;
}

// Spin curve: a steady, smooth turn with no bounce.
float turn(float s) {
	s = clamp(s, 0.0, 1.0);
	return s * s * (3.0 - 2.0 * s);
}
float angle_at(float s) { return -dir * HALF_PI * (1.0 - turn(s)); }
vec2 to_slab(vec2 p, float th) {
	float c = cos(th); float s = sin(th);
	return vec2(c * p.x + s * p.y, -s * p.x + c * p.y);
}
// >0 inside the screen, in pixels from its edge
float inside(vec2 q, vec2 half_res) {
	vec2 d = half_res - abs(q);
	return min(d.x, d.y);
}

// Black smoke attached to the rotating screen. It pours off the screen's bottom edge
// (the phone's bottom), streams along that edge the opposite way to the turn, spreads
// inward and breaks up. P is in the screen's own (rotating) frame. Returns how far past the visibility threshold the smoke is (<0 = none).
float smoke_at(vec2 P, vec2 half_res, vec2 cell) {
	bool land = half_res.x > half_res.y;
	// w = px in from the bottom edge, u = position along it (+ = the way smoke flows)
	float w = land ? dir * P.x + half_res.x : half_res.y - P.y;
	float u = land ? P.y : dir * P.x;
	float L = land ? half_res.y : half_res.x;
	float t = TIME;
	float dens = 0.0;
	for (int i = 0; i < STEPS; i++) {
		float age = float(i) / float(STEPS) * SPAN;
		float s = progress - age;
		if (s < 0.0) break;
		float rate = max(6.0 * s * (1.0 - s) / 1.5, 0.0);    // more smoke while it turns fast, none once settled
		vec2 j = vec2(fbm(P / 50.0 + vec2(age * 6.0, t * 0.9)),
					  fbm(P / 50.0 + vec2(5.2 - t * 0.7, age * 6.0))) - 0.5;
		float u0 = u - age * FLOW + j.x * (20.0 + age * 160.0);
		float w0 = w - age * SPREAD + j.y * (16.0 + age * 120.0);
		float band = 44.0 + age * 230.0;
		float taper = 1.0 - smoothstep(0.65, 0.95, abs(u0) / L);
		float life = pow(1.0 - age / SPAN, 0.5);
		dens = max(dens, rate * life * taper * (1.0 - abs(w0) / band));
	}
	float n = fbm(cell / 6.0 + vec2(t * 1.4, -t * 0.8));
	return dens - (n * 0.35 + 0.08);
}
vec3 smoke_col(float d, vec3 under) {
	if (d <= 0.0) return under;
	if (d > 0.22) return ink.rgb;
	if (d < 0.045) return rim_light.rgb;       // thin lit fringe
	return smoke.rgb;
}

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 half_res = res * 0.5;
	float th = angle_at(progress);
	// the screen itself: only rotated, at full size and full resolution
	vec2 q = to_slab(SCREEN_UV * res - half_res, th);
	vec3 col = inside(q, half_res) > 0.0 ? texture(screen_tex, q / res + 0.5).rgb : void_col.rgb;
	// the smoke lives on the rotating screen (its own 6px grid turns with it)
	vec2 cell = floor((q + half_res) / pixel);
	vec2 Ps = (cell + 0.5) * pixel - half_res;
	COLOR = vec4(smoke_col(smoke_at(Ps, half_res, cell), col), 1.0);
}
