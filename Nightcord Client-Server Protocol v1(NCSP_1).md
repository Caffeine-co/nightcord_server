# HTTP 接口
|接口|方法|含义|
|-|-|-|
|`/v1/user/register`|POST|用户注册|
|`/v1/user/login?isExecuteLogin={bool}`|POST|用户登录，签发身份凭证|
|`/v1/user/logout`|POST|用户退出登录，使相关凭证失效|
|`/v1/session/auth`|POST|身份验证、加密会话协商|
|`/v1/session/verify`|POST|加密会话确认、签发连接凭证|
|`/v1/ws`|GET/Upgrade|建立 WebSocket 连接|
|`/v1/admin/...`|待定|管理员接口|
# WebSocket 事件（解密后）
## 事件表
|类型|方向|分类|含义|
|-|-|-|-|
|`ping`|C→S|Request|应用层心跳|
|`pong`|S→C|Response|心跳响应|
|`session.ready`|S→C|Event|会话连接就绪|
|`session.expired`|S→C|Event|会话失效|
|`user.info.get`|C→S|Request|获取指定用户信息|
|`user.list.get`|C→S|Request|获取可见用户列表及在线状态|
|`user.online`|S→C|Event|用户上线|
|`user.offline`|S→C|Event|用户离线|
|`user.updated`|S→C|Event|用户资料变化|
|`convo.info.get`|C→S|Request|获取对话信息|
|`convo.list.get`|C→S|Request|获取可访问的对话列表|
|`convo.created`|S→C|Event|新增可访问的对话|
|`convo.updated`|S→C|Event|对话信息变化|
|`convo.removed`|S→C|Event|对话删除或访问权限丢失|
|`convo.switch`|C→S|Request|切换当前活动对话|
|`convo.user.joined`|S→C|Event|用户进入对话|
|`convo.user.left`|S→C|Event|用户离开对话|
|`convo.read`|C→S|Request|更新对话已读位置|
|`msg.pull`|C→S|Request|拉取历史消息|
|`msg.send`|C→S|Request|发送消息|
|`msg.created`|S→C|Event|新消息推送|
|`msg.revoke`|C→S|Request|撤回消息|
|`msg.revoked`|S→C|Event|消息撤回通知|
|`sync.pull`|C→S|Request|补充同步缺失事件|
|`error`|S→C|Event|无法关联到特定请求的协议或会话错误|
## 命名规则
- `资源.操作`
- `资源.子资源.操作`
- `资源.已发生的变化`
## 统一载荷结构
- 客户端请求
```json
{
  "type": "request",
  "action": "msg.send",
  "request_id": "req_0001",
  "data": {
    "convo_id": "10001",
    "client_msg_id": "cm_0001",
    "content": "晚上好"
  }
}
```
- 服务端响应
```json
{
  "type": "response",
  "action": "msg.send",
  "request_id": "req_0001",
  "code": 0,
  "data": {
    "msg_id": "20001",
    "seq": 125
  }
}
```
- 服务端主动推送
```json
{
  "type": "event",
  "action": "msg.created",
  "event_id": "30001",
  "data": {
    "msg_id": "20001",
    "convo_id": "10001",
    "user_id": "10086",
    "seq": 125,
    "content": "晚上好",
    "created_at": "2026-12-12T11:30:00Z"
  }
}
```
- 请求处理失败
```json
{
  "type": "response",
  "action": "msg.send",
  "request_id": "req_0001",
  "code": 40301,
  "message": "Conversation access denied",
  "data": null
}
```
# 子流程 Graph
## 注册
```mermaid
sequenceDiagram
    participant A as 用户
    participant B as 本地
    participant C as 客户端
    participant D as 服务端
    participant E as 数据库
    
    A->>C: 设定用户名（模仿推特用户名形式）、密码
    C->>C: 密码加盐哈希
    C->>D: POST /v1/user/register
    D->>D: 校验用户名字符组成
    D->>E: 检查用户名重复性
    D->>D: 签发用户登录凭证
    D->>E: 相关用户信息入库
    D->>C: return 用户登录凭证
    C->>B: 保存供使用
```
## 重新登录
```mermaid
sequenceDiagram
    participant A as 用户
    participant B as 本地
    participant C as 客户端
    participant D as 服务端
    participant E as 数据库
    
    A->>C: 输入用户名、密码
    C->>C: 密码加盐哈希
    C->>D: POST /v1/user/login?isExecuteLogin=False
    D->>E: 查询用户数据
    D->>C: return 用户信息进行确认
    C->>D: POST /v1/user/login?isExecuteLogin=True
    D->>D: 签发用户新登录凭证
    D->>E: 注销用户旧登录凭证
    D->>E: 新凭证和相关信息入库
    D->>C: return 用户新登录凭证
    C->>B: 保存供使用
```
## 凭证校验与混合加密体系建立
### 加密方案
|项目|选型|
|-|-|
|对称加密|AES-256-GCM|
|非对称加密|RSA-3072-OAEP|
|RSA 填充哈希|SHA-256|
|RSA 掩码生成函数|MGF1-SHA256|
|AES 密钥长度|32 Bytes|
|AES Nonce 长度|12 Bytes|
|AES 认证标签长度|16 Bytes|
|RSA 密钥长度|3072 bit|
```mermaid
sequenceDiagram
    participant A as 客户端
    participant B as 服务端
    
    B->>B: 生成并长期保存 RSA 密钥对
    B->>A: RSA 公钥硬编码
    A->>A: 生成随机 AES 密钥和 Nonce
    A->>A: RSA 公钥加密 AES 密钥
    A->>B: POST /v1/session/auth 传递 AES 密钥
    B->>B: RSA 私钥恢复 AES 密钥
    A->>B: POST /v1/session/verify 验证 AES 密钥一致性
    B->>B: 将 AES 密钥作为当前用户当前应用生命周期的数据密钥
```