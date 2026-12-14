# 总览
## HTTP 接口
|接口|方法|含义|
|-|-|-|
|`/v1/user/register`|POST|用户注册|
|`/v1/user/login`|POST|用户登录，签发身份凭证|
|`/v1/user/logout`|POST|用户退出登录，使相关凭证失效|
|`/v1/user/me`|GET|获取当前用户信息|
|`/v1/session/auth`|POST|身份验证、加密会话协商|
|`/v1/session/verify`|POST|加密会话确认、签发连接凭证|
|`/v1/ws`|GET/Upgrade|建立 WebSocket 连接|
|`/v1/admin/...`|待定|管理员接口|
## WebSocket 事件
### 事件表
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
### 命名规则
- `资源.操作`
- `资源.子资源.操作`
- `资源.已发生的变化`
### 统一载荷结构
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