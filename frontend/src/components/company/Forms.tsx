'use client'

import { forwardRef, TextareaHTMLAttributes, InputHTMLAttributes, SelectHTMLAttributes } from 'react'
import { cn } from '@/lib/utils'

export interface FormFieldProps {
  label: string
  error?: string
  hint?: string
  required?: boolean
  children: React.ReactNode
  className?: string
}

export function FormField({ label, error, hint, required, children, className }: FormFieldProps) {
  return (
    <div className={cn('space-y-1.5', className)}>
      <label className="block text-sm font-medium text-white">
        {label}
        {required && <span className="text-trustguard-red ml-1">*</span>}
      </label>
      {children}
      {error && <p className="text-sm text-trustguard-red flex items-center gap-1">⚠ {error}</p>}
      {hint && !error && <p className="text-sm text-gray-400">{hint}</p>}
    </div>
  )
}

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement> & { leftIcon?: React.ReactNode; rightIcon?: React.ReactNode }>(
  ({ className, leftIcon, rightIcon, ...props }, ref) => {
    return (
      <div className="relative">
        {leftIcon && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-gray-400">
            {leftIcon}
          </div>
        )}
        <input
          ref={ref}
          className={cn(
            'w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white placeholder-gray-500',
            'focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent',
            'transition-all duration-200',
            'disabled:opacity-50 disabled:cursor-not-allowed',
            leftIcon && 'pl-10',
            rightIcon && 'pr-10',
            className
          )}
          {...props}
        />
        {rightIcon && (
          <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none text-gray-400">
            {rightIcon}
          </div>
        )}
      </div>
    )
  }
)

Input.displayName = 'Input'

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaHTMLAttributes<HTMLTextAreaElement>>(
  ({ className, ...props }, ref) => (
    <textarea
      ref={ref}
      className={cn(
        'w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white placeholder-gray-500',
        'focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent',
        'transition-all duration-200 resize-none',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        className
      )}
      {...props}
    />
  )
)

Textarea.displayName = 'Textarea'

export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(
  ({ className, ...props }, ref) => (
    <select
      ref={ref}
      className={cn(
        'w-full bg-trustguard-bg border border-trustguard-border rounded-xl px-4 py-3 text-white',
        'focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:border-transparent',
        'transition-all duration-200 appearance-none',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        className
      )}
      {...props}
    >
      {props.children}
    </select>
  )
)

Select.displayName = 'Select'

export interface CheckboxProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label: string
  description?: string
}

export function Checkbox({ label, description, className, ...props }: CheckboxProps) {
  const id = props.id || `checkbox-${Math.random().toString(36).substr(2, 9)}`

  return (
    <div className={cn('flex items-start gap-3', className)}>
      <input
        type="checkbox"
        id={id}
        className="w-4 h-4 mt-0.5 rounded border-trustguard-border bg-trustguard-bg text-trustguard-teal focus:ring-trustguard-teal focus:ring-2"
        {...props}
      />
      <div>
        <label htmlFor={id} className="block text-sm font-medium text-white cursor-pointer">
          {label}
        </label>
        {description && <p className="text-sm text-gray-400 mt-0.5">{description}</p>}
      </div>
    </div>
  )
}

export interface RadioGroupProps {
  label: string
  options: { value: string; label: string; description?: string }[]
  value: string
  onChange: (value: string) => void
  className?: string
  orientation?: 'horizontal' | 'vertical'
  error?: string
}

export function RadioGroup({ label, options, value, onChange, className, orientation = 'vertical', error }: RadioGroupProps) {
  return (
    <div className={cn('space-y-2', className)}>
      <label className="block text-sm font-medium text-white">{label}</label>
      <div className={cn('flex gap-4', orientation === 'vertical' && 'flex-col')}>
        {options.map(option => (
          <label key={option.value} className="flex items-center gap-2 cursor-pointer">
            <input
              type="radio"
              value={option.value}
              checked={value === option.value}
              onChange={e => onChange(e.target.value)}
              className="w-4 h-4 border-trustguard-border bg-trustguard-bg text-trustguard-teal focus:ring-trustguard-teal focus:ring-2"
            />
            <div>
              <span className="text-sm font-medium text-white">{option.label}</span>
              {option.description && <p className="text-xs text-gray-400">{option.description}</p>}
            </div>
          </label>
        ))}
      </div>
      {error && <p className="text-sm text-trustguard-red">⚠ {error}</p>}
    </div>
  )
}

export interface SwitchProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label: string
  description?: string
}

export function Switch({ label, description, className, ...props }: SwitchProps) {
  const id = props.id || `switch-${Math.random().toString(36).substr(2, 9)}`

  return (
    <div className={cn('flex items-center gap-3', className)}>
      <label htmlFor={id} className="relative inline-flex items-center cursor-pointer">
        <input
          type="checkbox"
          id={id}
          className="sr-only peer"
          {...props}
        />
        <div className="w-11 h-6 bg-trustguard-border peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-trustguard-teal/30 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:start-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-trustguard-teal"></div>
      </label>
      <div>
        <p className="text-sm font-medium text-white">{label}</p>
        {description && <p className="text-xs text-gray-400">{description}</p>}
      </div>
    </div>
  )
}

export interface FileUploadProps {
  label?: string
  accept?: string
  multiple?: boolean
  maxSize?: number // in MB
  onFilesChange: (files: File[]) => void
  className?: string
  error?: string
  value?: File[]
}

export function FileUpload({ label, accept, multiple, maxSize = 10, onFilesChange, className, error, value }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const files = Array.from(e.dataTransfer.files)
      validateAndSetFiles(files)
    }
  }

  const handleClick = () => {
    fileInputRef.current?.click()
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const files = Array.from(e.target.files)
      validateAndSetFiles(files)
    }
  }

  const validateAndSetFiles = (files: File[]) => {
    const validFiles: File[] = []
    const errors: string[] = []

    files.forEach(file => {
      if (maxSize && file.size > maxSize * 1024 * 1024) {
        errors.push(`${file.name} exceeds ${maxSize}MB limit`)
      } else if (accept && !accept.split(',').some(type => file.type.match(type.replace('*', '.*')))) {
        errors.push(`${file.name} has invalid file type`)
      } else {
        validFiles.push(file)
      }
    })

    if (errors.length > 0) {
      // Show first error
      console.error(errors[0])
    }

    onFilesChange(validFiles)
  }

  const removeFile = (index: number) => {
    const newFiles = [...(value || [])]
    newFiles.splice(index, 1)
    onFilesChange(newFiles)
  }

  return (
    <div className={cn('space-y-2', className)}>
      {label && <label className="block text-sm font-medium text-white">{label}</label>}
      <div
        ref={fileInputRef}
        className={cn(
          'relative border-2 border-dashed rounded-2xl p-8 text-center transition-all duration-200 cursor-pointer',
          dragActive
            ? 'border-trustguard-teal bg-trustguard-teal/5'
            : 'border-trustguard-border hover:border-trustguard-teal/50'
        )}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={handleClick}
      >
        <input
          type="file"
          ref={fileInputRef}
          accept={accept}
          multiple={multiple}
          onChange={handleFileChange}
          className="absolute inset-0 opacity-0 cursor-pointer"
        />
        <div className="flex flex-col items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-trustguard-teal/10 flex items-center justify-center text-trustguard-teal">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          <div>
            <p className="text-white font-medium">Drag & drop files here, or click to browse</p>
            <p className="text-sm text-gray-400 mt-1">
              {accept ? `Accepted: ${accept}` : 'All file types accepted'}
              {maxSize && ` • Max size: ${maxSize}MB`}
              {multiple && ' • Multiple files allowed'}
            </p>
          </div>
        </div>
      </div>

      {value && value.length > 0 && (
        <div className="space-y-2">
          <p className="text-sm font-medium text-gray-400">Selected files:</p>
          <div className="space-y-1">
            {value.map((file, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-trustguard-bg border border-trustguard-border rounded-xl">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-trustguard-teal/10 flex items-center justify-center text-trustguard-teal">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a1 1 0 101.414 1.414l6.586-6.586a1 1 0 00-1.414-1.414z" />
                    </svg>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-white truncate max-w-xs">{file.name}</p>
                    <p className="text-xs text-gray-400">{(file.size / 1024).toFixed(1)} KB</p>
                  </div>
                </div>
                <button
                  onClick={() => removeFile(index)}
                  className="p-1.5 text-gray-400 hover:text-trustguard-red transition-colors"
                  aria-label="Remove file"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {error && <p className="text-sm text-trustguard-red">⚠ {error}</p>}
    </div>
  )
}

import { useState, useRef } from 'react'