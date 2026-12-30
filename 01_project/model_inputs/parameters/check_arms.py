"""Cross-check paired B2 arm frames, local axes, limits and wrist Jacobians.
Run in 01_model with MuJoCo and NumPy. No controller, no time integration and no writes."""
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
import mujoco as mj
import csv,hashlib,json
def require(ok,label):
 if not ok:raise ValueError(label)
def pose(x,R):
 T=np.eye(4);T[:3,:3]=R;T[:3,3]=x;return T
def ori(k,t):
 a=np.asarray(k,dtype=float);require(abs(a@a-1.)<1.e-12,'unit axis')
 K=np.array([[0.,-a[2],a[1]],[a[2],0.,-a[0]],[-a[1],a[0],0.]])
 return np.eye(3)+np.sin(t)*K+(1.-np.cos(t))*(K@K)
def parse(s):return np.fromstring(s,sep=' ')
def check(folder):
 root=Path(folder)
 dig={}
 def file(p):
  k=root/p;dig[p]=hashlib.sha256(k.read_bytes()).hexdigest()
  return k
 def origin(s):
  ux=s.find('origin').attrib
  r,p,y=parse(ux.get('rpy','0 0 0'))
  return pose(parse(ux['xyz']),ori([0,0,1],y)@ori([0,1,0],p)@ori([1,0,0],r))
 def mat(q):
  data=np.zeros(9);mj.mju_quat2Mat(data,q);return data.reshape(3,3)
 def error(x,y):return float(np.max(np.abs(x-y)))
 with file('POSES.csv').open('r',encoding='utf-8-sig',newline='')as f:poses=list(csv.DictReader(f))
 require(len(poses)>=6,'recorded states')
 S=np.diag([1.,-1.,1.]);z=np.array([0.,.400,0.])
 stats={};base0=None;angles=[]
 for tier in ['PREDICTED','BASIC']:
  label='B2_S29'+('_BASIC'if tier=='BASIC'else'')
  U=ET.parse(file(label+'.urdf')).getroot()
  joints={q.attrib['name']:q for q in U.findall('joint')}
  m=mj.MjModel.from_xml_path(str(file(label+'.xml')));d=mj.MjData(m)
  roots={};chain={};mp={};lim={};axes={};masses={}
  for side in 'AB':
   f='arm_'+side+'__'
   mount=joints[f+'mount'];require(mount.attrib['type']=='fixed' and mount.find('parent').attrib['link']=='CUBE_R2'and mount.find('child').attrib['link']==f+'base_link',f)
   v=m.body(f+'base_link');require(m.body(int(v.parentid[0])).name=='CUBE_WORLD',f)
   T=origin(mount);require(error(T,pose(v.pos,mat(v.quat)))<1.e-11,f)
   require(abs(np.linalg.det(T[:3,:3])-1)<1e-12,'proper rotation')
   roots[side]=T;chain[side]=[];mp[side]=[];axes[side]=[];lim[side]=[];masses[side]=[]
   prev=f+'base_link'
   for n in range(1,7):
    a=f+'joint'+str(n);target=f+'link'+str(n)
    node=joints[a];b=m.body(target);j=m.joint(a)
    require(node.attrib['type']=='revolute' and node.find('parent').attrib['link']==prev and node.find('child').attrib['link']==target,a)
    require(int(b.parentid[0])==m.body(prev).id and int(j.bodyid[0])==b.id and int(j.type[0])==int(mj.mjtJoint.mjJNT_HINGE),a)
    X=origin(node);axis=parse(node.find('axis').attrib['xyz']);rng=np.array([float(node.find('limit').attrib[t]) for t in ['lower','upper']])
    require(error(X,pose(b.pos,mat(b.quat)))<1e-11 and error(axis,j.axis)<1e-12 and error(rng,j.range)<1e-12 and not any(j.pos) and m.qpos0[j.qposadr[0]]==0.,a)
    chain[side].append(X);mp[side].append((int(j.qposadr[0]),int(j.dofadr[0])))
    axes[side].append(axis);lim[side].append(rng);masses[side].append(float(b.mass[0]));prev=target
  A,B=roots.values();ep=error(B[:3,3],S@A[:3,3]+z);eR=error(B[:3,:3],S@A[:3,:3]@S)
  require(max(ep,eR)<1e-12,'mount symmetry')
  for arr in [chain,axes,lim]:require(np.array_equal(arr['A'],arr['B']),'shared arm chain')
  if base0 is not None:
   for side in 'AB':require(error(roots[side],base0[side])<1.e-12,'mount between mass cases')
  base0=roots
  # Same six-coordinate function for either arm. Wrist point is the link6 frame origin.
  def fk(q):
   T=np.eye(4);pts=[];directions=[]
   for x,k,a in zip(chain['A'],axes['A'],q):
    T=T@x;pts.append(T[:3,3]);directions.append(T[:3,:3]@k);T=T@pose(np.zeros(3),ori(k,a))
   angular=np.stack(directions)
   return T,np.c_[np.cross(angular,T[:3,3]-np.stack(pts)),angular].T
  errs=np.zeros(4)
  for row in poses:
   qv={ss:np.deg2rad([float(row[ss+str(i)+' °']) for i in range(1,7)]) for ss in 'AB'}
   for side in 'AB':d.qpos[[i for i,j in mp[side]]]=qv[side]
   mj.mj_forward(m,d)
   for side in 'AB':
    b=m.body('arm_'+side+'__link6').id;r=m.body('CUBE_WORLD').id
    Tf,J=fk(qv[side]);Ts=roots[side]@Tf
    baseR=d.xmat[r].reshape(3,3);meas=pose(baseR.T@(d.xpos[b]-d.xpos[r]),baseR.T@d.xmat[b].reshape(3,3))
    a,w=np.empty((2,3,m.nv));mj.mj_jacBody(m,d,a,w,b);cols=[j for i,j in mp[side]]
    K=(baseR@roots[side][:3,:3]).T
    errs=np.maximum(errs,[error(meas[:3,3],Ts[:3,3]),error(meas[:3,:3],Ts[:3,:3]),error(K@a[:,cols],J[:3]),error(K@w[:,cols],J[3:])])
  require(float(max(errs))<1e-10,'FK/J')
  stats[tier]=dict(wrist_samples=2*len(poses),root_difference_m=ep,root_rotation_error=eR,max_abs_xyz_m=errs[0],max_abs_rotation=errs[1],max_abs_linear_J=errs[2],max_abs_angular_J=errs[3],link_kg=masses)
 return dict(frame='CUBE_WORLD / CUBE_R2',mirror_Y_m=.2,transform_local_to_body={s:v.tolist()for s,v in roots.items()},joint_axes_local=np.asarray(axes['A']).tolist(),limits_rad=np.asarray(lim['A']).tolist(),zero_chain=[q.tolist()for q in chain['A']],references=dig,checked=stats,notes='同一套六轴局部运动学。每侧使用自己的基座、关节角以及各杆惯性。只比较到 link6 原点，未假设工具、工件、整星或两臂轨迹对称。')
if __name__=='__main__':print(json.dumps(check(Path(__file__).parent),ensure_ascii=False,indent=2))
