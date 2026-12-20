// Triangle soup distances in mm for knee_travel.py. Build once per fixed mesh.
// Test segment / face intersections, vertex projections and all edge pairs.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct Vec {
    double x,y,z;
    double operator[](int i) const { return i==0?x:i==1?y:z; }
    Vec operator+(Vec b)const{return{x+b.x,y+b.y,z+b.z};}
    Vec operator-(Vec b)const{return{x-b.x,y-b.y,z-b.z};}
    Vec operator*(double a)const{return{x*a,y*a,z*a};}
    double dot(Vec b)const{return x*b.x+y*b.y+z*b.z;}
    Vec cross(Vec b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double sq()const{return dot(*this);}
};
struct Tri {Vec p[3];};
struct Box {
    Vec lo{1e9,1e9,1e9}, hi{-1e9,-1e9,-1e9};
    void add(Vec v){
        lo={min(lo.x,v.x),min(lo.y,v.y),min(lo.z,v.z)};
        hi={max(hi.x,v.x),max(hi.y,v.y),max(hi.z,v.z)};
    }
    double gap(const Box& b) const {
        double d=0;
        for(int i=0;i<3;i++){
            double x=max(0.,max(lo[i]-b.hi[i],b.lo[i]-hi[i]));
            d+=x*x;
        }
        return d;
    }
};
struct Closest {
    double d=1e18;
    Vec a{},b{};
    void record(Vec p,Vec q,bool rev=false){
        double dd=(p-q).sq();
        if(dd<d){d=dd;a=rev?q:p;b=rev?p:q;}
    }
    void faces(const Tri& t,const Tri& f,bool rev){
        Vec o=f.p[0],u=f.p[1]-o,v=f.p[2]-o,n=u.cross(v);
        double nn=n.sq();
        if(nn<1e-20)return;
        auto inside=[&](Vec w){
            double x=w.cross(v).dot(n), y=u.cross(w).dot(n);
            return x>=0 && y>=0 && x+y<=nn;
        };
        for(int i=0;i<3;i++){
            Vec p=t.p[i],q=t.p[(i+1)%3],w=p-o;
            double h=w.dot(n),k=(q-o).dot(n);
            if(h*h<nn*d && inside(w))record(p,p-n*(h/nn),rev);
            if(h*k<0){
                Vec hit=p+(q-p)*(h/(h-k));
                if(inside(hit-o))record(hit,hit);
            }
        }
    }
    void test(const Tri& t,const Tri& f){
        faces(t,f,false);faces(f,t,true);
        for(int i=0;i<3;i++)for(int j=0;j<3;j++){
            Vec p=t.p[i],q=f.p[j],u=t.p[(i+1)%3]-p,v=f.p[(j+1)%3]-q,w=p-q;
            double A=u.sq(),B=u.dot(v),C=v.sq(),D=w.dot(u),E=w.dot(v);
            if(A<1e-20||C<1e-20)continue;
            double den=A*C-B*B;
            double s=den>1e-14*A*C?clamp((B*E-C*D)/den,0.,1.):0;
            double r=clamp((B*s+E)/C,0.,1.);
            s=clamp((B*r-D)/A,0.,1.);
            record(p+u*s,q+v*r);
        }
    }
};
struct Tree {
    struct Node {Box box;int begin,end,left=-1,right=-1;};
    vector<Tri> tris;
    vector<Node> nodes;
    int split(int a,int b){
        int i=nodes.size();
        Node n{{},a,b};
        for(int k=a;k<b;k++)for(auto v:tris[k].p)n.box.add(v);
        nodes.push_back(n);
        if(b-a>4){
            Vec size=n.box.hi-n.box.lo;
            int j=size.x>size.y?0:1;
            if(size.z>size[j])j=2;
            int mid=(a+b)/2;
            auto centre=[&](const Tri& t){return t.p[0][j]+t.p[1][j]+t.p[2][j];};
            nth_element(tris.begin()+a,tris.begin()+mid,tris.begin()+b,
                        [&](const Tri& x,const Tri& y){return centre(x)<centre(y);});
            int l=split(a,mid),r=split(mid,b);
            nodes[i].left=l;nodes[i].right=r;
        }
        return i;
    }
    void visit(int i,const Box& box,const Tri& t,Closest& hit)const{
        const Node& n=nodes[i];
        if(n.left<0){
            for(int k=n.begin;k<n.end;k++)hit.test(t,tris[k]);
        }else{
            int a=n.left,b=n.right;
            double x=box.gap(nodes[a].box),y=box.gap(nodes[b].box);
            if(x>y){swap(a,b);swap(x,y);}
            if(x<hit.d)visit(a,box,t,hit);
            if(y<hit.d)visit(b,box,t,hit);
        }
    }
};
extern "C" Tree* index_mesh(Tri* data,int n){
    auto t=new Tree;
    t->tris.assign(data,data+n);
    t->split(0,n);
    return t;
}
extern "C" void release_mesh(Tree* t){delete t;}
extern "C" double distance_mm(Tree* fixed,Tri* moving,int count,Vec* result){
    Closest hit;
    for(int i=0;i<count && hit.d>0;i++){
        Box box;
        for(Vec p:moving[i].p)box.add(p);
        if(box.gap(fixed->nodes[0].box)<hit.d)fixed->visit(0,box,moving[i],hit);
    }
    result[0]=hit.a;result[1]=hit.b;
    return sqrt(hit.d);
}
