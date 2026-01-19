import React from 'react';
import './Form.css';

export const FormGroup = ({ children, error = null }) => {
  return (
    <div className="form-group">
      {children}
      {error && <span className="form-error">{error}</span>}
    </div>
  );
};

export const FormLabel = ({ children, required = false, htmlFor }) => {
  return (
    <label className="form-label" htmlFor={htmlFor}>
      {children}
      {required && <span className="form-required">*</span>}
    </label>
  );
};

export const FormInput = ({ 
  type = 'text', 
  placeholder = '', 
  value, 
  onChange,
  error = false,
  disabled = false,
  id,
  name
}) => {
  return (
    <input
      type={type}
      id={id}
      name={name}
      className={`form-input ${error ? 'form-input-error' : ''}`}
      placeholder={placeholder}
      value={value}
      onChange={onChange}
      disabled={disabled}
    />
  );
};

export const FormSelect = ({ 
  options = [], 
  value, 
  onChange,
  error = false,
  disabled = false,
  id,
  name,
  placeholder = 'Select...'
}) => {
  return (
    <select
      id={id}
      name={name}
      className={`form-select ${error ? 'form-input-error' : ''}`}
      value={value}
      onChange={onChange}
      disabled={disabled}
    >
      <option value="">{placeholder}</option>
      {options.map((option) => (
        <option key={option.value} value={option.value}>
          {option.label}
        </option>
      ))}
    </select>
  );
};

export const FormTextarea = ({ 
  placeholder = '', 
  value, 
  onChange,
  error = false,
  disabled = false,
  id,
  name,
  rows = 4
}) => {
  return (
    <textarea
      id={id}
      name={name}
      className={`form-textarea ${error ? 'form-input-error' : ''}`}
      placeholder={placeholder}
      value={value}
      onChange={onChange}
      disabled={disabled}
      rows={rows}
    />
  );
};
