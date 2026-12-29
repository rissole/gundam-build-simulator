"""Check the single heel mat and both sides of finger installation from the manual stands."""
import hand_cart as cart



def thumb_stand(hand,back):
    if hand<0:
        return 1.30,4.30 if back>=.25 else 4.60
    return 1.24,{.55:2.85,.40:2.90,.25:2.95,.10:3.,0:3.}[back]


def check(arm):
    import hand_way as way
    hand = cart.HAND
    frame = cart.frame
    post = hand*frame.POST
    deck = cart.bench()+cart.bridge_back()+frame.finger_post(post)+cart.lifting.side_stems()
    near = cart.for_hand(arm)
    heel = [q for p in cart.palm.SUB.pieces if p.page in ("wrist","heel")
            and not hasattr(p,"drive") for q in cart.seated(p.placed)]
    pins = [s for q in heel if q.key=="AR-622" for s in cart.palm_fixture(q,0)]
    stock = near+heel+pins+cart.slotted(deck)+cart.waiting(frame.GATE)+frame.parked_feed(post)
    for ring in cart.heel_heads():
        for floor in (0,cart.MAT[2]):
            cart.view(cart.MATS[0],cart.out(ring),stock,cart.CROUCH+floor)

    hang, fit = (-hand*1.30,4.60),(hand*1.44,3.85)
    plug = hand*1.44,3.50
    for stand in (hang,fit,plug):
        assert min(way.pt(rect,*way.W(*stand)) for _,rect in way.obstacles("in"))>way.BODY
    fixed = near+deck+cart.waiting(frame.ASIDE)
    fixed += [q for page in cart.palm.SUB.pages[:13] for p in cart.palm.SUB.on(page)
              for q in cart.seated(p.placed)]
    count = 0
    for row in cart.ORDER:
        h = cart.H+row
        back = cart.fp.HANG
        bar = cart.carrier(row,back)
        ready = fixed+frame.feed(h,back,post)+bar
        for stem in (q for q in bar if q.key=="stem"):
            cart.view(hang,face(stem,False),ready)
            count += 1
        fixed += cart.for_hand(cart.knuckle(row,(90,0,0)))
        drive = frame.feed(h,0,post)+cart.carrier(row)
        for p in cart.digit(row).pieces:
            if p.page=="palm":
                for q in cart.seated(p.placed):
                    floor = cart.MAT[2] if hand>0 else 0
                    if p.pn=="AR-566":
                        eye = cart.CROUCH if row>.30 else 1.63
                        cart.view(plug,face(q,False),fixed+drive,eye+floor)
                    else:
                        cart.view(fit,face(q,True),fixed+drive,1.63+floor)
                    fixed.append(q)
                    count += 1
    port = near+cart.bench()+cart.waiting(frame.ASIDE)+cart.pick()
    port += frame.finger_post(hand*frame.PARKED)+frame.parked_feed(hand*frame.PARKED)
    port += [q for page in cart.palm.SUB.pages[:13] for p in cart.palm.SUB.on(page)
             for q in cart.seated(p.placed)]
    for row in cart.ORDER:
        port += cart.for_hand(cart.knuckle(row,(0,0,0)))
        port += [q for p in cart.digit(row).pieces if p.page=="palm" for q in cart.seated(p.placed)]
    port += [q for p in cart.thumb.SUB.pieces if p.page!="palm" for q in cart.seated(p.placed)]
    plug = next(q for p in cart.thumb.SUB.pieces if p.page=="palm" for q in cart.seated(p.placed))
    x,y,z = ((a+b)/2 for a,b in zip(plug.lo,plug.hi))
    for back in (.55,.40,.25,.10,0):
        cart.view(thumb_stand(hand,back),(x+hand*back,y,z-.08),port)
    assert count==4*(4+1+4)
    print("Left" if hand>0 else "Right", "hand: four heel rings, 16 empty sleeves, four plug seats, 16 screw seats and five thumb plug positions visible.")


def face(q,back):
    """Aim just beyond the sleeve nose or the back of the fitting at its seat."""
    x,_,z = ((a+b)/2 for a,b in zip(q.lo,q.hi))
    return x,q.hi[1]+.001 if back else q.lo[1]-.001,z


if __name__=="__main__":
    arm = [q for q in cart.arm_at_mast() if q.hi[1]>2.6]
    for cart.HAND in (1,-1):
        check(arm)
