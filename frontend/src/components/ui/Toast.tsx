import React, { useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  CheckCircleIcon, 
  ExclamationTriangleIcon, 
  XCircleIcon,
  InformationCircleIcon,
  XMarkIcon
} from '@heroicons/react/24/outline'
import { useNotificationStore } from '@/store'
import { classNames } from '@/utils'

export const Toast: React.FC = () => {
  const { notifications, removeNotification } = useNotificationStore()

  useEffect(() => {
    notifications.forEach((notification) => {
      if (notification.duration) {
        const timer = setTimeout(() => {
          removeNotification(notification.id)
        }, notification.duration)

        return () => clearTimeout(timer)
      }
    })
  }, [notifications, removeNotification])

  const getIcon = (type: string) => {
    switch (type) {
      case 'success':
        return <CheckCircleIcon className="w-6 h-6 text-green-400" />
      case 'error':
        return <XCircleIcon className="w-6 h-6 text-red-400" />
      case 'warning':
        return <ExclamationTriangleIcon className="w-6 h-6 text-yellow-400" />
      case 'info':
        return <InformationCircleIcon className="w-6 h-6 text-blue-400" />
      default:
        return <InformationCircleIcon className="w-6 h-6 text-blue-400" />
    }
  }

  const getColors = (type: string) => {
    switch (type) {
      case 'success':
        return 'border-green-400/20 bg-green-400/10'
      case 'error':
        return 'border-red-400/20 bg-red-400/10'
      case 'warning':
        return 'border-yellow-400/20 bg-yellow-400/10'
      case 'info':
        return 'border-blue-400/20 bg-blue-400/10'
      default:
        return 'border-blue-400/20 bg-blue-400/10'
    }
  }

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2 max-w-sm">
      <AnimatePresence>
        {notifications.map((notification) => (
          <motion.div
            key={notification.id}
            initial={{ opacity: 0, x: 100, scale: 0.8 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, x: 100, scale: 0.8 }}
            className={classNames(
              'glass-card p-4 border',
              getColors(notification.type)
            )}
          >
            <div className="flex items-start space-x-3">
              {getIcon(notification.type)}
              <div className="flex-1 min-w-0">
                <p className="text-white font-medium text-sm">
                  {notification.title}
                </p>
                <p className="text-white/70 text-xs mt-1">
                  {notification.message}
                </p>
              </div>
              <button
                onClick={() => removeNotification(notification.id)}
                className="text-white/50 hover:text-white/80 transition-colors"
              >
                <XMarkIcon className="w-4 h-4" />
              </button>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  )
}
