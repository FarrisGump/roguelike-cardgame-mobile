shader_type canvas_item;
// Alien sprite: white impact flash, and eyes that light up with the chakra colour when awakened.
uniform vec4 glow_color : source_color = vec4(0.3, 1.0, 0.5, 1.0);
uniform float eye_glow = 0.0;   // 0..1
uniform float flash = 0.0;      // 0..1 white flash
uniform float sheet_height = 64.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float row = floor(UV.y * sheet_height);
	bool eye_black = distance(c.rgb, vec3(0.051, 0.047, 0.118)) < 0.04 && row >= 16.0 && row <= 29.0;
	if (eye_black && eye_glow > 0.0) {
		// keep a dark rim pixel pattern so the eye shape still reads
		float pulse = 0.75 + 0.25 * sin(TIME * 4.0);
		c.rgb = mix(c.rgb, glow_color.rgb, eye_glow * pulse * 0.7);
	}
	c.rgb = mix(c.rgb, vec3(1.0), flash * c.a);
	COLOR = c;
}
