import APIService from 'frontend/services/api.service';
import {
  CreateTaskRequest,
  Task,
  TasksResponse,
  UpdateTaskRequest,
} from 'frontend/types/task';

class TaskService extends APIService {
  private getAuthHeader(token: string) {
    return {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    };
  }

  async getTasks(
    accountId: string,
    token: string,
    page: number = 1,
    size: number = 10,
  ): Promise<TasksResponse> {
    try {
      const response = await this.apiClient.get(
        `/accounts/${accountId}/tasks?page=${page}&size=${size}`,
        this.getAuthHeader(token),
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  async getTaskById(
    accountId: string,
    taskId: string,
    token: string,
  ): Promise<Task> {
    try {
      const response = await this.apiClient.get(
        `/accounts/${accountId}/tasks/${taskId}`,
        this.getAuthHeader(token),
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  async createTask(
    accountId: string,
    task: CreateTaskRequest,
    token: string,
  ): Promise<Task> {
    try {
      const response = await this.apiClient.post(
        `/accounts/${accountId}/tasks`,
        task,
        this.getAuthHeader(token),
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  async updateTask(
    accountId: string,
    taskId: string,
    task: UpdateTaskRequest,
    token: string,
  ): Promise<Task> {
    try {
      const response = await this.apiClient.patch(
        `/accounts/${accountId}/tasks/${taskId}`,
        task,
        this.getAuthHeader(token),
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  async deleteTask(
    accountId: string,
    taskId: string,
    token: string,
  ): Promise<{ success: boolean }> {
    try {
      await this.apiClient.delete(
        `/accounts/${accountId}/tasks/${taskId}`,
        this.getAuthHeader(token),
      );
      return { success: true };
    } catch (error) {
      throw this.handleError(error);
    }
  }

  private handleError(error: any): Error {
    const message =
      error?.response?.data?.message || error?.message || 'An error occurred';
    return new Error(message);
  }
}

export default new TaskService();
