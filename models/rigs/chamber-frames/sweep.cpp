// Optional fast path for check.py. Same barycentric grid as points(), without
// thinning. Test both directions, including points buried far from a surface.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;

struct V {
    double x,y,z;
    double operator[](int i) const { return i==0 ? x : i==1 ? y : z; }
    V operator+(V q) const { return {x+q.x,y+q.y,z+q.z}; }
    V operator-(V q) const { return {x-q.x,y-q.y,z-q.z}; }
    V operator*(double k) const { return {x*k,y*k,z*k}; }
    double dot(V q) const { return x*q.x+y*q.y+z*q.z; }
    double norm2() const { return dot(*this); }
    V cross(V q) const { return {y*q.z-z*q.y,z*q.x-x*q.z,x*q.y-y*q.x}; }
};

struct Triangle {
    V a,b,c;
    // Signed intersections along +X, with check.py's edge perturbation.
    int winding(V p) const {
        V u=b-a,v=c-a,d=p-a;
        double det=u.y*v.z-u.z*v.y;
        if(abs(det)<1e-14) return 0;
        double s=(d.y*v.z-d.z*v.y)/det,t=(u.y*d.z-u.z*d.y)/det;
        return s>=0 && t>=0 && s+t<=1 && u.x*s+v.x*t>d.x ? (det>0 ? 1 : -1) : 0;
    }
    bool near(V p,double tol) const {
        V n=(b-a).cross(c-a);
        double h=n.dot(p-a);
        if(h*h>tol*tol*n.norm2()) return false;
        bool inside=n.norm2()>0;
        V prev=c;
        for(V q:{a,b,c}) {
            V e=q-prev,d=p-prev;
            if(e.cross(d).dot(n)<0) inside=false;
            if(e.norm2() && (d-e*clamp(d.dot(e)/e.norm2(),0.,1.)).norm2()<=tol*tol) return true;
            prev=q;
        }
        return inside;
    }
};

struct Box {
    V lo{1e9,1e9,1e9}, hi{-1e9,-1e9,-1e9};
    void include(V q) {
        lo={min(lo.x,q.x),min(lo.y,q.y),min(lo.z,q.z)};
        hi={max(hi.x,q.x),max(hi.y,q.y),max(hi.z,q.z)};
    }
    bool contains(V q,double t=0) const {
        return q.x>=lo.x-t && q.x<=hi.x+t && q.y>=lo.y-t && q.y<=hi.y+t && q.z>=lo.z-t && q.z<=hi.z+t;
    }
};

struct Tree : Box {
    Triangle *first,*last;
    Tree *left=nullptr,*right=nullptr;
    Tree(Triangle *begin,Triangle *end):first(begin),last(end) {
        for(auto f=first;f!=last;++f) { include(f->a); include(f->b); include(f->c); }
        if(last-first<=6) return;
        V w=hi-lo;
        int k=w.x>w.y ? 0 : 1;
        if(w.z>w[k]) k=2;
        auto mid=first+(last-first)/2;
        nth_element(first,mid,last,[k](const Triangle &a,const Triangle &b){
            return (a.a+a.b+a.c)[k]<(b.a+b.b+b.c)[k];
        });
        left=new Tree(first,mid);
        right=new Tree(mid,last);
    }
    ~Tree(){ delete left; delete right; }
    // Project target boxes onto (X, radius). Reject whole orbits that
    // cannot enter a leaf box at any angle about X.
    bool orbit(double x,double r2) const {
        if(x<lo.x || x>hi.x) return false;
        auto sq=[](double v){return v*v;};
        if(r2<sq(clamp(0.,lo.y,hi.y))+sq(clamp(0.,lo.z,hi.z)) ||
           r2>max(sq(lo.y),sq(hi.y))+max(sq(lo.z),sq(hi.z))) return false;
        return !left || left->orbit(x,r2) || right->orbit(x,r2);
    }
    int winding(V p) const {
        if(p.x>hi.x || p.y<lo.y || p.y>hi.y || p.z<lo.z || p.z>hi.z) return 0;
        if(left) return left->winding(p)+right->winding(p);
        int count=0;
        for(auto f=first;f!=last;++f) count+=f->winding(p);
        return count;
    }
    bool near(V p,double t) const {
        if(!contains(p,t)) return false;
        if(left) return left->near(p,t)||right->near(p,t);
        for(auto f=first;f!=last;++f) if(f->near(p,t)) return true;
        return false;
    }
};

struct Pose {
    V origin,x,y,z;
    V apply(V p) const { return origin+x*p.x+y*p.y+z*p.z; }
};

// The union of inverse-transformed target boxes bounds every possible hit.
extern "C" int sweep(Triangle *src,int ns,Triangle *dst,int nd,Pose *poses,int count,
                     double step,double tol,V *hit,int turn) {
    Tree target(dst,dst+nd);
    Box possible;
    for(int i=0;i<count;i++) {
        Pose m=poses[i];
        for(double x:{target.lo.x,target.hi.x})
        for(double y:{target.lo.y,target.hi.y})
        for(double z:{target.lo.z,target.hi.z}) {
            V d=V{x,y,z}-m.origin;
            possible.include({m.x.dot(d),m.y.dot(d),m.z.dot(d)});
        }
    }
    int best=count;
    for(int k=0;k<ns && best;k++) {
        auto f=src[k];
        V u=f.b-f.a,v=f.c-f.a;
        int n=1+int(sqrt(max({u.norm2(),v.norm2(),(f.b-f.c).norm2()}))/step);
        for(int i=0;i<=n;i++) for(int j=0;j<=n-i;j++) {
            V p=f.a+u*(double(i)/n)+v*(double(j)/n);
            if(!possible.contains(p,1e-8)) continue;
            if(turn && !target.orbit(p.x,p.y*p.y+p.z*p.z)) continue;
            for(int t=0;t<best;t++) {
                V q=poses[t].apply(p);
                if(target.contains(q) && target.winding(q+V{0,1.3e-7,2.9e-7})>0 && !target.near(q,tol)) {
                    best=t;
                    *hit=q;
                }
            }
        }
    }
    return best;
}
