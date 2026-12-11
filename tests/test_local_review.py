"""Synthetic geometry and explicit-review safeguards, without VF media."""
import copy
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).parents[1]/"src"))
from local_review import project,corners
from apply_local_reviews import apply


def test_project_inverts_camera_pose_and_uses_intrinsics():
    pose=np.eye(4);pose[:3,3]=[1.,2.,3.]
    calib={"cam_to_velo":pose.tolist(),"cam_intrinsic":[[100.,0.,50.],[0.,200.,60.],[0.,0.,1.]],"distortion":[0.]*5}
    uv,z,_=project(np.array([[2.,4.,13.]]),calib)
    np.testing.assert_allclose(uv,[[60.,100.]])
    np.testing.assert_allclose(z,[10.])


def test_corners_keep_dimensions_at_quarter_turn():
    b=dict(x=3.,y=4.,z=5.,l=4.,w=2.,h=1.,yaw=np.pi/2)
    xyz=corners(b)
    np.testing.assert_allclose(xyz.mean(axis=0),[3.,4.,5.])
    np.testing.assert_allclose(np.ptp(xyz,axis=0),[2.,4.,1.])


def test_missing_visual_finding_does_not_become_ok():
    queue=[dict(phase="T6-QC",lot="lo1",frame="s01f00",box_id="p1",**{"class":"Car"})]
    with pytest.raises(ValueError,match="explicit visual"):
        apply(queue,{},[],[])


def test_apply_preserves_qc_identity_and_requires_valid_severity():
    queue=[dict(phase="T6-QC",lot="lo1",frame="s01f00",box_id="p1",**{"class":"Car"})]
    qc=[dict(queue[0],lot_sha256="a"*64,reviewer="",code="",level="",note="")]
    finding={"1":dict(code="E6",level="chinh",note="camera shows a pole, not a car")}
    original=copy.deepcopy(qc)
    _,reviewed=apply(queue,finding,[],qc)
    for key in ("lot","frame","box_id","class","lot_sha256"):
        assert reviewed[0][key]==original[0][key]
    assert reviewed[0]["code"]=="E6" and reviewed[0]["reviewer"]=="P1"
    finding["1"]["level"]=""
    with pytest.raises(ValueError,match="review level"):
        apply(queue,finding,[],qc)
