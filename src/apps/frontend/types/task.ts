export type Task = {
  id: string;
  account_id: string;
  title: string;
  description: string;
  created_at: string;
  updated_at: string;
};

export type CreateTaskRequest = {
  title: string;
  description: string;
};

export type UpdateTaskRequest = {
  title: string;
  description: string;
};

export type TasksResponse = {
  items: Task[];
  pagination_params: {
    page: number;
    size: number;
    offset: number;
  };
  total_count: number;
  total_pages: number;
};

export type TaskErrorResponse = {
  message: string;
  code: string;
};
