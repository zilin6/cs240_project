# cs240_project
## MIS 
- now : O( $\frac{1}{\mu^2}$ )
- future O(c/ $\mu$)
- proceed in phase where each phase takes O(1/ $\mu$) and each timne reduce maximum degree fron $n^{1-(i-1)\alpha}$ to $n^{1-i\alpha}$
- choose $\alpha = \frac{\mu}{2}$ ,so after O($\frac{1}{\mu}$),maximum degree will be at most $n^{\mu}$，then nwe can finish the algorithm one more round in just central machine
- N(v) : neighbours of v
-  $N^{+}$(v) : N(v) $\cup$ {v} 
-  $N^{+}$(I) : (set I $\in$ v ) $\cup_{v \in I} N^{+}(v)$ 
-  $N_{I}(v)$ : N(v) \ $N^{+}(I)$ ， means the set of neighbours of v which are not in I and not adjacent to a vertex in I
-  $d_{I}(v) = |N_{I}(v)|$ if v $\notin$ ,otherwise $d_{I}(v) = 0$
-   
### 
note : heavy vertex是动态变化的，因为在该phase中，如果其他节点被加入MIS，那么v的一些邻居就会被移除，导致v的剩余度数$d_{I}(v)$下降，不在满足heavy 的要求


- 因此 每一轮迭代都要更新I 以及set I 的相邻节点的集合，用于计算后续的$d_{I}(v)$

- 伪代码
  - 第一步 ： 算出heavy vertex 的集合
  - while 循环 知道heavy vertex 的集合中的个数小于阈值
    - 第二步 ： 将beavy vertex 随机划分成若干组
    - 第三步 ： 这一步在central vertex上运行， 从每一组中随机选择一个节点 （需要满足条件） 将其加入独立集I （采样）
    - 第四步 ： 更新heavy set 
  - while 循环结束后，在central vertex中运行，找到heavy_vertex中的最大独立集，并将其加入到I中


### debug
python runner_new.py 2> log.txt