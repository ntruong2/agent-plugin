// Written by SpriteCast's export.py: a shot's bullet, sent by a SpriteCastShooter. It flies along `velocity` (units a second), its frames
// turning at `fps`, and is gone after `life` seconds; Hit() plays the burst where it is and removes it. A burst is one of these too,
// played once where it stands.
using UnityEngine;

public class SpriteCastBullet : MonoBehaviour
{
    public Vector2 velocity;
    public Sprite[] frames;
    public float fps = 24;
    public float life = 2;
    public bool loop = true;
    public Sprite[] impact;
    public float impactFps = 24;

    float t;
    SpriteRenderer r;

    public void Set(Sprite[] f, float rate, Vector2 v, float seconds, bool loops)
    {
        frames = f; fps = rate; velocity = v; life = seconds; loop = loops; t = 0;
        r = GetComponent<SpriteRenderer>();
        if (r != null && frames != null && frames.Length > 0) r.sprite = frames[0];
    }

    void Update() { Step(Time.deltaTime); }

    // moves and turns it on by `dt` seconds (Update calls it; a test may too)
    public void Step(float dt)
    {
        if (r == null) r = GetComponent<SpriteRenderer>();
        t += dt;
        transform.position += (Vector3)(velocity * dt);
        if (frames != null && frames.Length > 0)
        {
            int i = Mathf.FloorToInt(t * fps);
            if (!loop && i >= frames.Length) { Remove(); return; }
            r.sprite = frames[loop ? i % frames.Length : i];
        }
        if (t >= life) Remove();
    }

    // the burst where it landed, then gone
    public void Hit()
    {
        if (impact != null && impact.Length > 0)
        {
            var go = new GameObject("Impact");
            go.transform.position = transform.position; go.transform.localScale = transform.localScale;
            var ir = go.AddComponent<SpriteRenderer>(); ir.sortingOrder = r != null ? r.sortingOrder : 1;
            go.AddComponent<SpriteCastBullet>().Set(impact, impactFps, Vector2.zero, impact.Length / Mathf.Max(1, impactFps) + 0.05f, false);
        }
        Remove();
    }

    void Remove() { if (Application.isPlaying) Destroy(gameObject); else DestroyImmediate(gameObject); }
}
