import { Client } from '@langchain/langgraph-sdk';

export interface AgentCaller {
  projectId: string;
  actorId: string;
  serviceToken: string;
}

export interface AgentClientOptions {
  apiUrl: string;
  caller?: AgentCaller;
}

/** 为一个已验证的 actor 创建一个客户端。在项目后端中使用它。 */
export function createAgentClient({ apiUrl, caller }: AgentClientOptions): Client {
  return new Client({
    apiUrl,
    defaultHeaders: caller && {
      Authorization: `Bearer ${caller.serviceToken}`,
      'X-InkIsle-Project': caller.projectId,
      'X-InkIsle-Actor': caller.actorId,
    },
  });
}
