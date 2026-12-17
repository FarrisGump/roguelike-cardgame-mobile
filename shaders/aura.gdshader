shader_type canvas_item;
// Flickering pixel aura hugging the meditating alien's silhouette.
// The rect is centred on the 64x64 sprite; all maths is in sprite pixels.
uniform vec4 aura_color : source_color = vec4(0.3, 1.0, 0.5, 1.0);
uniform float intensity = 1.0;
uniform float flash = 0.0;
uniform float awaken = 0.0;      // 0 seated .. 1 power stance (arms raised)          // 0..1 burst when the chakra changes
uniform float rect_size = 112.0;
uniform float sprite_size = 64.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
			   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float ellipse(vec2 p, vec2 c, vec2 r) {
	return (length((p - c) / r) - 1.0) * min(r.x, r.y);
}
float body(vec2 p) {
	float head = ellipse(p, vec2(31.5, 20.0), vec2(14.0, 15.0));
	float torso = ellipse(p, vec2(32.0, 45.0), vec2(9.5, 9.0));
	float legs = ellipse(p, vec2(31.5, 55.0), vec2(15.5, 4.5));
	float body = min(head, min(torso, legs));
	if (awaken > 2.0) {   // power stance arms: the stance was dropped, he stays seated
		float arm_l = ellipse(p, vec2(16.0, 22.0), vec2(5.0, 11.0));
		float arm_r = ellipse(p, vec2(48.0, 22.0), vec2(5.0, 11.0));
		body = min(body, min(arm_l, arm_r));
	}
	return body;
}

void fragment() {
	vec2 p = floor(UV * rect_size) + 0.5 - (rect_size - sprite_size) * 0.5;
	float t = TIME;
	float d = body(p);
	// flame noise scrolls upward; flames get taller towards the head
	float n = noise(vec2(p.x * 0.22, p.y * 0.14 + t * 1.8)) * 0.65
			+ noise(vec2(p.x * 0.5, p.y * 0.35 + t * 3.1)) * 0.35;
	float up = clamp((44.0 - p.y) / 44.0, 0.0, 1.0);
	float breath = 1.2 * sin(t * 1.5708);       // 4 s breathing cycle
	float reach = (9.0 + breath + flash * 8.0) * intensity;
	float field = d - n * (3.0 + 7.0 * up);
	float a = 0.0;
	vec3 col = aura_color.rgb;
	bool checker = mod(p.x + p.y, 2.0) < 1.0;
	if (field < reach) { a = checker ? 0.35 : 0.0; }
	if (field < reach * 0.66) { a = 0.32; }
	if (field < reach * 0.36) { a = 0.55; }
	if (field < reach * 0.12) { a = 0.8; col = mix(col, vec3(1.0), 0.45); }
	COLOR = vec4(col, a);
}
