import React, { useEffect, useState } from 'react';
import toast from 'react-hot-toast';

import { Task } from '../../types/task';
import taskService from '../../services/task.service';
import TaskModal from '../../components/task/task-modal';
import TaskItem from '../../components/task/task-item';
import { getAccessTokenFromStorage } from '../../utils/storage-util';

interface TaskListProps {
  accountId: string;
}

const TaskList: React.FC<TaskListProps> = ({ accountId }) => {
  const accessToken = getAccessTokenFromStorage();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const pageSize = 10;

  useEffect(() => {
    loadTasks();
  }, [currentPage, accountId]);

  const loadTasks = async () => {
    if (!accessToken) {
      toast.error('Authentication token not found');
      return;
    }
    setIsLoading(true);
    try {
      const response = await taskService.getTasks(
        accountId,
        accessToken.token,
        currentPage,
        pageSize,
      );
      setTasks(response.items);
      setTotalPages(response.total_pages);
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : 'Failed to load tasks',
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateClick = () => {
    setSelectedTask(null);
    setIsModalOpen(true);
  };

  const handleEditClick = (task: Task) => {
    setSelectedTask(task);
    setIsModalOpen(true);
  };

  const handleDeleteClick = async (taskId: string) => {
    if (confirm('Are you sure you want to delete this task?')) {
      if (!accessToken) {
        toast.error('Authentication token not found');
        return;
      }
      try {
        await taskService.deleteTask(accountId, taskId, accessToken.token);
        toast.success('Task deleted successfully');
        loadTasks();
      } catch (error) {
        toast.error(
          error instanceof Error ? error.message : 'Failed to delete task',
        );
      }
    }
  };

  const handleModalClose = () => {
    setIsModalOpen(false);
    setSelectedTask(null);
  };

  const handleModalSave = async () => {
    handleModalClose();
    loadTasks();
  };

  return (
    <div className="rounded-sm border border-stroke bg-white px-7.5 py-6 shadow-default dark:border-strokedark dark:bg-boxdark sm:px-7.5 xl:pb-1">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <h3 className="text-xl font-semibold text-black dark:text-white">
          Tasks
        </h3>
        <button
          onClick={handleCreateClick}
          className="inline-flex items-center justify-center rounded-md bg-primary py-2 px-6 text-center font-medium text-white hover:bg-opacity-90"
        >
          Add New Task
        </button>
      </div>

      {/* Loading State */}
      {isLoading && (
        <div className="text-center py-8">
          <p className="text-bodydark">Loading tasks...</p>
        </div>
      )}

      {/* Empty State */}
      {!isLoading && tasks.length === 0 && (
        <div className="text-center py-8">
          <p className="text-bodydark">
            No tasks found. Create one to get started!
          </p>
        </div>
      )}

      {/* Tasks List */}
      {!isLoading && tasks.length > 0 && (
        <div className="space-y-4">
          {tasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onEdit={() => handleEditClick(task)}
              onDelete={() => handleDeleteClick(task.id)}
            />
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="mt-6 flex justify-center gap-2">
          <button
            onClick={() => setCurrentPage((prev) => Math.max(prev - 1, 1))}
            disabled={currentPage === 1}
            className="disabled:opacity-50 px-4 py-2 border border-stroke rounded hover:bg-gray-100 dark:border-strokedark dark:hover:bg-boxdark"
          >
            Previous
          </button>
          <span className="px-4 py-2">
            Page {currentPage} of {totalPages}
          </span>
          <button
            onClick={() =>
              setCurrentPage((prev) => Math.min(prev + 1, totalPages))
            }
            disabled={currentPage === totalPages}
            className="disabled:opacity-50 px-4 py-2 border border-stroke rounded hover:bg-gray-100 dark:border-strokedark dark:hover:bg-boxdark"
          >
            Next
          </button>
        </div>
      )}

      {/* Modal */}
      <TaskModal
        isOpen={isModalOpen}
        task={selectedTask}
        accountId={accountId}
        onClose={handleModalClose}
        onSave={handleModalSave}
      />
    </div>
  );
};

export default TaskList;
