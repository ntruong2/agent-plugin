// Written by SpriteCast's export.py, put on a character's prefab when one of its animations is a shot. On the frame a shot fires on it
// sends the bullet from the muzzle (a SpriteCastBullet in the scene, not a child: it flies on when the character moves):
//     GetComponent<SpriteCastShooter>().Fired += b => { /* test its hits as you like; b.Hit() plays the burst where it lands */ };
// Shoot(anim, i) sends one more by hand.
using System;
using UnityEngine;

public class SpriteCastShooter : MonoBehaviour
{
    [Serializable]
    public class Shot
    {
        public string anim;            // the Animator state, e.g. shoot_east
        public int frames;             // its body frames
        public int[] fire;             // the frames it fires on
        public Vector2[] at;           // where the bullet leaves on each, units from the feet (the root)
        public Sprite[] bullet;        // its frames, the pivot at its point
        public float bulletFps = 24;
        public Vector2 dir = Vector2.right;
        public float speed;            // units a second
        public Sprite[] impact;        // the burst where it lands, the pivot at its middle
        public float impactFps = 24;
    }

    public Shot[] shots = new Shot[0];
    public float life = 2;             // seconds a bullet flies before it is gone
    public int sortingOrder = 1;
    public event Action<SpriteCastBullet> Fired;

    Animator animator;
    int lastState, lastFrame = -1;

    void Awake() { animator = GetComponent<Animator>(); }

    void Update() { Step(); }

    // the frame the Animator shows now: a shot's bullet leaves on its fire frames (Update calls it; a test may too)
    public void Step()
    {
        if (animator == null) animator = GetComponent<Animator>();
        var info = animator.GetCurrentAnimatorStateInfo(0);
        if (info.shortNameHash != lastState) { lastState = info.shortNameHash; lastFrame = -1; }
        foreach (var s in shots)
        {
            if (Animator.StringToHash(s.anim) != info.shortNameHash || s.frames <= 0) continue;
            int abs = Mathf.FloorToInt(info.normalizedTime * s.frames + 1e-4f);
            if (!info.loop) abs = Mathf.Min(abs, s.frames - 1);
            if (abs == lastFrame) return;
            for (int f = lastFrame + 1; f <= abs; f++)               // (every frame passed since the last look, a slow frame rate skips none)
            {
                int i = Array.IndexOf(s.fire, ((f % s.frames) + s.frames) % s.frames);
                if (i >= 0) Shoot(s, i);
            }
            lastFrame = abs;
            return;
        }
    }

    public SpriteCastBullet Shoot(Shot s, int i)
    {
        var go = new GameObject("Bullet");
        go.transform.position = transform.TransformPoint(s.at[i]);
        var sc = transform.lossyScale; go.transform.localScale = new Vector3(Mathf.Abs(sc.x), Mathf.Abs(sc.y), 1);
        var r = go.AddComponent<SpriteRenderer>(); r.sortingOrder = sortingOrder;
        var b = go.AddComponent<SpriteCastBullet>();
        b.Set(s.bullet, s.bulletFps, (Vector2)transform.TransformVector(s.dir.normalized) * s.speed, life, true);     // (a root flipped by a negative x scale shoots the other way)
        b.impact = s.impact; b.impactFps = s.impactFps;
        Fired?.Invoke(b);
        return b;
    }
}
