import React, { useEffect, useState } from 'react';
import toast from 'react-hot-toast';

import { Task, CreateTaskRequest, UpdateTaskRequest } from '../../types/task';
import taskService from '../../services/task.service';
import { getAccessTokenFromStorage } from '../../utils/storage-util';

interface TaskModalProps {
  isOpen: boolean;
  task: Task | null;
  accountId: string;
  onClose: () => void;
  onSave: () => void;
}

const TaskModal: React.FC<TaskModalProps> = ({
  isOpen,
  task,
  accountId,
  onClose,
  onSave,
}) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (task) {
      setTitle(task.title);
      setDescription(task.description || '');
    } else {
      setTitle('');
      setDescription('');
    }
  }, [task, isOpen]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!title.trim()) {
      toast.error('Title is required');
      return;
    }

    const accessToken = getAccessTokenFromStorage();
    if (!accessToken) {
      toast.error('Authentication token not found');
      return;
    }

    setIsSubmitting(true);
    try {
      if (task) {
        // Update existing task
        const updateData: UpdateTaskRequest = {
          title: title.trim(),
          description: description.trim(),
        };
        await taskService.updateTask(
          accountId,
          task.id,
          updateData,
          accessToken.token,
        );
        toast.success('Task updated successfully');
      } else {
        // Create new task
        const createData: CreateTaskRequest = {
          title: title.trim(),
          description: description.trim(),
        };
        await taskService.createTask(accountId, createData, accessToken.token);
        toast.success('Task created successfully');
      }
      onSave();
      onClose();
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : 'Failed to save task',
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-9999 flex items-center justify-center bg-black/50">
      <div className="w-full max-w-md rounded-lg bg-white p-6 shadow-lg dark:bg-boxdark">
        {/* Header */}
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-xl font-semibold text-black dark:text-white">
            {task ? 'Edit Task' : 'Create New Task'}
          </h3>
          <button
            onClick={onClose}
            disabled={isSubmitting}
            className="text-bodydark hover:text-black dark:hover:text-white"
          >
            ✕
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Title Field */}
          <div>
            <label className="mb-2.5 block font-medium text-black dark:text-white">
              Title <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Enter task title"
              disabled={isSubmitting}
              className="w-full rounded border border-stroke bg-transparent px-5 py-3 text-black outline-none transition focus:border-primary active:border-primary disabled:cursor-default disabled:bg-whiter dark:border-form-strokedark dark:bg-form-input dark:text-white dark:focus:border-primary"
            />
          </div>

          {/* Description Field */}
          <div>
            <label className="mb-2.5 block font-medium text-black dark:text-white">
              Description
            </label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Enter task description"
              disabled={isSubmitting}
              rows={4}
              className="w-full rounded border border-stroke bg-transparent px-5 py-3 text-black outline-none transition focus:border-primary active:border-primary disabled:cursor-default disabled:bg-whiter dark:border-form-strokedark dark:bg-form-input dark:text-white dark:focus:border-primary"
            />
          </div>

          {/* Buttons */}
          <div className="flex gap-3 justify-end pt-4">
            <button
              type="button"
              onClick={onClose}
              disabled={isSubmitting}
              className="rounded border border-stroke px-5 py-2.5 font-medium text-black hover:bg-gray-100 disabled:opacity-50 dark:border-strokedark dark:text-white dark:hover:bg-boxdark-2"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="rounded bg-primary px-5 py-2.5 font-medium text-white hover:bg-opacity-90 disabled:opacity-50"
            >
              {isSubmitting ? 'Saving...' : 'Save Task'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default TaskModal;
