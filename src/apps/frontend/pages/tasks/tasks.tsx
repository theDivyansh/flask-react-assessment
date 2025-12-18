import React from 'react';

import { useAccountContext } from 'frontend/contexts';
import TaskList from '../dashboard/task-list';

const Tasks: React.FC = () => {
  const { accountDetails } = useAccountContext();

  return (
    <div className="mx-auto max-w-screen-2xl p-4 md:p-6 2xl:p-10">
      {/* Page Title */}
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-black dark:text-white">Tasks</h1>
        <p className="text-bodydark mt-2">
          Manage your tasks with ease - create, edit, and delete tasks
        </p>
      </div>

      {/* Tasks List Component */}
      {accountDetails?.id && <TaskList accountId={accountDetails.id} />}
    </div>
  );
};

export default Tasks;
