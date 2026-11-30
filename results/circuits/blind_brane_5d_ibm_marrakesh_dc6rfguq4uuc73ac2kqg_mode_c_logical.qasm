// Blind Brane 5D Mode C (Logical) at t = 1.256637
OPENQASM 3.0;
include "stdgates.inc";
bit[3] vis;
qubit[5] q;
h q[1];
cx q[1], q[0];
cx q[1], q[2];
cry(2*pi/3) q[0], q[3];
cry(2*pi/3) q[2], q[4];
barrier q[0], q[1], q[2], q[3], q[4];
p(2*pi/5) q[3];
p(2.033281476926104) q[4];
barrier q[0], q[1], q[2], q[3], q[4];
cry(-2*pi/3) q[0], q[3];
cry(-2*pi/3) q[2], q[4];
cx q[1], q[2];
cx q[1], q[0];
h q[1];
vis[0] = measure q[0];
vis[1] = measure q[1];
vis[2] = measure q[2];

