shader_type canvas_item;

uniform float warmth : hint_range(0.0, 1.0) = 0.35;
uniform float vignette : hint_range(0.0, 1.0) = 0.45;
uniform float contrast : hint_range(0.5, 2.0) = 1.12;
uniform float saturation : hint_range(0.0, 2.0) = 1.15;

void fragment() {
	vec4 col = texture(TEXTURE, UV);
	// contrast
	col.rgb = (col.rgb - 0.5) * contrast + 0.5;
	// saturation
	float luma = dot(col.rgb, vec3(0.299, 0.587, 0.114));
	col.rgb = mix(vec3(luma), col.rgb, saturation);
	// golden hour warmth
	col.rgb = mix(col.rgb, col.rgb * vec3(1.15, 0.95, 0.75), warmth);
	// vignette
	vec2 uv = UV - 0.5;
	float v = 1.0 - dot(uv, uv) * vignette * 2.5;
	col.rgb *= clamp(v, 0.0, 1.0);
	COLOR = col;
}
